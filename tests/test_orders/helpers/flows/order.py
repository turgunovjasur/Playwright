"""Uch A2 biznes testcase uchun order list/create/save/reopen gatewaylari."""
from contextlib import contextmanager
import re
from urllib.parse import unquote, urlsplit
import allure
from playwright.sync_api import expect
from tests.runners.helpers.preparation.stock_guard import require_available
from tests.shared.list_search import search_list_by_field, find_list_record
from tests.test_orders.helpers.navigation import open_order_list, open_order_view, order_view_route, OrderPage
from tests.shared.amounts import parse_amount
from tests.shared.grid_columns import column_index, grid_labels
from tests.shared.navigation import ORDER_VIEW_BUTTON_NAME, open_form_from_list
from utils.base_pages.angular_base_page import _lookup_query_finished


ORDER_EDIT_SAVE = "anor/mdeal/order/order+edit$save"


def allow_order_edit_retry(order_id, *, delivery_number=None, operation=None):
    """Only allow the identified edit during a retry, never an extra click."""
    from tests.runners.helpers.retry.reconcile import allow_absent_ui_write, is_retry

    if is_retry():
        identity = {"deal_id": order_id}
        if delivery_number is not None:
            identity["delivery_number"] = delivery_number
        allow_absent_ui_write(ORDER_EDIT_SAVE, identity=identity, operation=operation)


def promotion_card(page, name):
    """02.11.2026 live A2 DOM: aksiya nomi va switch bitta article ichida."""
    card = page.locator("article").filter(has=page.get_by_text(name, exact=True))
    expect(card).to_have_count(1)
    expect(card).to_be_visible()
    return card


def open_new_order(page):
    base = OrderPage(page)
    with allure.step("Order ro'yxatini ochish"):
        open_order_list(base, a2=True)
    with allure.step("Oddiy order yaratish formasini ochish"):
        open_form_from_list(page, heading="Заказ (создание)",
                            url=re.compile(r"/a2/anor/mdeal/order/order(?:%2[Bb]|\+)add(?:[?#]|$)"))


def existing_order(case):
    """Resolve the same saved order before Add or stock/offer selection.

    This is identity recovery only. Each consumer still checks its own amounts,
    goods, status and unfinished business assertions on the returned View.
    """
    from tests.runners.helpers.retry.reconcile import is_retry, ui_row, confirm_entity
    from tests.runners.helpers.retry.state import ACTIVE
    page, base = case.page, OrderPage(case.page)
    with allure.step("Yaratishdan oldin TTN bo‘yicha orderni qidirish"):
        open_order_list(base)
        base.grid_setting(menu_name="Настройка таблицы", field_name="Номер ТТН", search_name="Номер ТТН")
        row = find_list_record(base, "order_list", "delivery_number", case.reference)
        identity = str(row["deal_id"]) if row else None
        if is_retry():
            journal = ACTIVE.get()
            prior_id = (journal.previous("entity:order:" + case.reference) or {}).get("entity_id")
            pinned = getattr(journal.item.config, "_retry_plan", {}).get("saved_order")
            if pinned and (pinned["reference"] != case.reference or prior_id != pinned["id"]):
                raise AssertionError("Davom ettirilayotgan order IDsi yoki TTN mos emas")
            if prior_id and identity and identity != prior_id:
                raise AssertionError("Ro‘yxatdagi TTN oldingi order ID siga mos kelmadi")
            identity = prior_id or identity
            if not identity:
                # A list filter can hide a saved order. Check before issuing another Save.
                saved = ui_row(page, "trade/tdeal/order/order_list:table",
                               ["deal_id", "delivery_number"], "delivery_number", case.reference)
                identity = str(saved["deal_id"]) if saved else None
        if not identity:
            return None
        open_order_view(base, identity)
        base.form_view(label="ИД заказа", expect_value=str(identity))
        base.form_view(label="Номер ТТН", expect_value=case.reference)
        base.form_view(label="Клиент", expect_value=case.client)
        confirm_entity("order", case.reference, identity)
        return str(identity)


def saved_quantities(page, product, price_type, warehouses):
    """Read current saved quantities to distinguish pre-edit and post-edit states."""
    base = OrderPage(page)
    grid = page.locator("smt-table:visible").last
    headers = grid_labels(grid)
    if headers.count("Количество продажи") != 1:
        raise AssertionError("Saved order miqdor ustuni yagona emas")
    expect(grid.locator(".smt-data-row")).to_have_count(len(warehouses))
    values = []
    for warehouse in warehouses:
        row = grid.locator(".smt-data-row").filter(has=page.get_by_text(product, exact=True)).filter(
            has=page.get_by_text(price_type, exact=True)).filter(has=page.get_by_text(warehouse, exact=True))
        expect(row).to_have_count(1)
        values.append(parse_amount(base.grid_cell(row, column_index(headers, "Количество продажи"), return_value=True, remove_spaces=True)))
    return tuple(values)


def include_request_orders(base):
    """Arizadan olingan buyurtmalar ikkala ro‘yxatda ham odatda yashirilgan."""
    with allure.step("Manba filtriga «Заявка на заказ»ni qo‘shish"):
        base.grid_controller(open_filter=True)
        dialog = base.page.get_by_role("dialog")
        source = "Заявка на заказ"
        if base.checkbox(label=source, root=dialog, return_value=True):
            base.click(name="Закрыть фильтры", exact=True, root=dialog)
        else:
            base.checkbox(label=source, root=dialog, checked=True)
            base.checkbox(label=source, root=dialog, expect_checked=True)
            base.click(name="Применить", exact=True, root=dialog)
        expect(dialog).to_be_hidden()
        base.wait_for_loader()


def save_order_by_reference(page, reference, *, from_request=False):
    base = OrderPage(page)
    from tests.runners.helpers.retry.reconcile import is_retry, ui_row, allow_absent_ui_write, confirm_entity
    if is_retry():
        with allure.step("Retry: avvalgi TTN bilan saqlangan orderni serverdan qidirish"):
            row = ui_row(page, "trade/tdeal/order/order_list:table",
                         ["deal_id", "delivery_number"], "delivery_number", reference, document_kind="order")
            if row:
                confirm_entity("order", reference, row["deal_id"])
                from tests.runners.helpers.retry.state import ACTIVE
                page.goto(ACTIVE.get().ui_root + "/a2/" + order_view_route(row["deal_id"]))
                base.expect_page(heading="Заказ / Просмотр", url="order_view")
                base.form_view(label="Номер ТТН", expect_value=reference)
                base.form_view(label="ИД заказа", expect_value=str(row["deal_id"]))
                return str(row["deal_id"])
            allow_absent_ui_write("anor/mdeal/order/order+add$save", identity={"delivery_number": reference})
    with allure.step("Orderni saqlab ro'yxatga qaytish"):
        _confirm_order_save(base)
        base.expect_page(heading="Заказы", url="order_list")
        saved = ui_row(page, "trade/tdeal/order/order_list:table", ["deal_id", "delivery_number"], "delivery_number", reference)
        if not saved:
            from tests.runners.helpers.retry.state import RetryBlocked
            raise RetryBlocked("Order Save’dan keyin exact TTN topilmadi; qayta Save yuborilmadi")
        confirm_entity("order", reference, saved["deal_id"])
    with allure.step("Unique TTN bo'yicha aynan yangi orderni topish"):
        column = base.grid_setting(menu_name="Настройка таблицы", field_name="Номер ТТН", search_name="Номер ТТН")
        base.wait_for_loader()
        if from_request:
            include_request_orders(base)
        rows = page.locator("smt-data-table:visible .smt-data-row")
        current_search = page.get_by_role("main").get_by_role("searchbox").input_value()
        already_found = (
            current_search == reference
            and rows.count() == 1
            and base.grid_cell(rows.first, column, return_value=True) == reference
        )
        if not already_found:
            if current_search == reference:
                # Let the grid apply the empty filter before submitting the same TTN again.
                def cleared(response):
                    return (unquote(urlsplit(response.url).path).endswith("/trade/tdeal/order/order_list:table")
                            and _lookup_query_finished(response.request, "", "delivery_number"))

                with page.expect_response(cleared) as pending:
                    base.grid_controller(search="")
                if not pending.value.ok:
                    raise AssertionError(f"TTN qidiruvini tozalash HTTP {pending.value.status} qaytardi")
                pending.value.finished()
            found = find_list_record(base, "order_list", "delivery_number", reference,
                                     also_match={"deal_id": saved["deal_id"]})
            if found is None:
                raise AssertionError(f"TTN {reference} qidiruvida saqlangan order {saved['deal_id']} topilmadi")
        expect(rows).to_have_count(1)
        row = base.grid(reference)
        reference_cell = base.grid_cell(row, column)
        expect(reference_cell).to_have_text(reference)
        reference_cell.get_by_text(reference, exact=True).click()
    with allure.step("Saqlangan order viewini ochish"):
        base.click(name=ORDER_VIEW_BUTTON_NAME)
        base.expect_page(heading="Заказ / Просмотр", url="order_view")
        base.form_view(label="Номер ТТН", expect_value=reference)
        identity = base.form_view(label="ИД заказа", expect_value=str(saved["deal_id"]), return_value=True).strip()
        return identity


def _confirm_order_save(base):
    base.click(name="Сохранить", exact=True)
    base.confirm_biruni("Сохранить?")


def save_to_order_view(base):
    _confirm_order_save(base)
    base.expect_page(heading="Заказ / Просмотр", url="order_view")


def save_edited_order(page, order_id, reference):
    """Viewdan ochilgan edit Save'dan keyin o'sha Viewga qaytadi.

    Create flow ro'yxatga qaytadi; bu yo'l esa saqlangan target ID va TTNni
    bevosita qaytgan viewdan tekshiradi. Kutilmagan route fallback qilinmaydi.
    """
    base = OrderPage(page)
    with allure.step("Tahrirlangan orderni saqlash va o‘sha order viewiga qaytish"):
        base.expect_page(heading="Заказ (изменение)", url=re.compile(r"/a2/anor/mdeal/order/order(?:%2[Bb]|\+)edit(?:[?#]|$)"))
        save_to_order_view(base)
        base.form_view(label="Номер ТТН", expect_value=reference)
        return base.form_view(label="ИД заказа", expect_value=order_id, return_value=True).strip()


def open_order_summary(page, *, expected_total=None):
    """Yakunlashga o'tib, Order formasidagi yagona jami maydonini kutadi."""
    base = OrderPage(page)
    with allure.step("Order yakunlash bosqichini ochish"):
        base.click(name="Далее", exact=True)
        forms = page.locator("main form:visible")
        total_label = page.locator("label").filter(has_text=re.compile(r"^\s*ИТОГО\s*$"), visible=True)
        expect(forms.locator(total_label)).to_have_count(1)
        summary_form = forms.filter(has=total_label)
        if expected_total is None:
            base.input(label="ИТОГО", root=summary_form)
        else:
            base.input(label="ИТОГО", root=summary_form, expect_value=str(expected_total))


def reopen_order_goods(page):
    base = OrderPage(page)
    with allure.step("Saqlangan orderni tahrirga qayta ochish"):
        base.click(name="Редактировать", exact=True)
        base.expect_page(heading="Заказ (изменение)", url=re.compile(r"/a2/anor/mdeal/order/order(?:%2[Bb]|\+)edit(?:[?#]|$)"))
    with allure.step("Saqlangan mahsulotlar bosqichini ochish"):
        base.click(name="Далее", exact=True)
        base.text("Название", "Кол-во")


def select_order_client(page, client, *, room=re.compile(r"\S"), staff=re.compile(r"\S")):
    """Yangi buyurtmada xona va shtat yuklangach, mijozni nomi bo‘yicha tanlash."""
    base = OrderPage(page)
    with allure.step("Ish zonasi va shtatni tekshirib, mijozni nomi bilan qidirish"):
        base.b_input(label="Рабочая зона", expect_value=room)
        base.b_input(label="Штат", expect_value=staff)
        base.b_input(label="Клиент", value=client, lookup_route="order+add:persons")


def select_client_product(page, client, product, price_type, *, room=re.compile(r"\S"), staff=re.compile(r"\S")):
    """Klientni tanlab, mahsulot bosqichida kerakli narxdagi qatorni ochadi."""
    with allure.step("Klientni tanlab orderga mahsulot qo‘shish"):
        open_goods_for_client(page, client, room=room, staff=staff)
        return select_order_product(page, product, price_type)


@contextmanager
def product_loaded(page, product_id, price_type_id):
    """Wait for this selection's price and stock before editing its quantity."""
    def matches(response):
        if not unquote(urlsplit(response.url).path).endswith("/order/order+add:get_product_data"):
            return False
        data = response.request.post_data_json
        return (str(data["product_id"]) == str(product_id)
                and str(data["price_type_id"]) == str(price_type_id))

    with page.expect_response(matches) as loaded:
        yield
    if not loaded.value.ok:
        raise AssertionError(f"Mahsulot ma’lumotlarini yuklash HTTP {loaded.value.status}")
    loaded.value.finished()


def select_order_product(page, product, price_type, *, warehouse="Основной склад", index=0, lot=None):
    """Mahsulotni ombor va narx varianti bilan tanlash; pagination b_input ichida."""
    base = OrderPage(page)
    metadata = (price_type, warehouse)
    if lot:
        base.click(name="Разбить по номерам карточек и срокам годности", exact=True, index=index)
        metadata += (lot,)
    if index == 0:
        base.b_input(label="Название", value=product,
                     option_contains=metadata, exact=True)
    else:
        grid = page.locator("smt-table:visible").first
        base.b_input(placeholder="Выберите...", index=index, root=grid, value=product,
                     option_contains=metadata, exact=True)
    row = page.locator(".smt-data-row:visible").filter(
        has=page.get_by_text(price_type, exact=True)).filter(
        has=page.get_by_text(warehouse, exact=True))
    expect(row).to_have_count(1)
    base.text(price_type, warehouse, root=row)
    return row


def open_product_picker(base):
    base.click(name="Подбор", exact=True)
    heading = base.page.get_by_role("heading", name="Заказ (подбор)", exact=True)
    expect(heading).to_be_visible()
    return heading


def open_goods_for_client(page, client, *, room=re.compile(r"\S"), staff=re.compile(r"\S")):
    base = OrderPage(page)
    select_order_client(page, client, room=room, staff=staff)
    base.click(name="Далее", exact=True)
    base.text("Название", "Кол-во")


def open_new_order_goods(case):
    open_new_order(case.page)
    with allure.step("1 - Guruh mijozini tanlab ТМЦ bosqichini ochish"):
        open_goods_for_client(case.page, case.client, room=case.room, staff=case.staff)


def open_order_offers(case, *, caption):
    page = case.page
    base = OrderPage(page)

    def offers_loaded(response):
        return response.request.method == "POST" and unquote(urlsplit(response.url).path).endswith(
            "/order/order+add:find_extra_data"
        )

    with page.expect_response(offers_loaded) as offers:
        open_promotions_tab(base)
    finish_offers(case, base, offers, caption=caption)


def finish_offers(case, base, offers, *, caption="Aksiyani hisoblash javobi"):
    case.check(caption, 200, offers.value.status)
    offers.value.finished()
    base.wait_for_loader()


def fill_order_reference(base, reference, status):
    base.input(label="Номер товарно-транспортной накладной", value=reference)
    base.ui_select(label="Статус", value=status)


def fill_cash_order_summary(base, *, total, discount, reference, status):
    base.click(name="Далее", exact=True)
    base.b_input(label="Тип оплаты", value="Наличные деньги", clear=True)
    base.input(label="ИТОГО", expect_value=str(total))
    base.input(label="Сумма скидки/наценки", expect_value=str(discount))
    fill_order_reference(base, reference, status)


def expect_order_identity(base, order_id, client):
    base.form_view(label="ИД заказа", expect_value=order_id)
    base.form_view(label="Клиент", expect_value=client)


def open_promotions_tab(base):
    base.tab(name=re.compile(r"^Акции"))


def client_order_rows(case, base, *, count):
    search_list_by_field(base, "order_list", "person_name", case.client)
    rows = case.page.locator("smt-data-table:visible .smt-data-row")
    expect(rows).to_have_count(count)
    return rows


def expect_uzs_draft(case, base):
    expect_order_identity(base, case.orders[-1], case.client)
    base.form_view(label="Статус", expect_value="Черновик")
    base.form_view(label="Валюта", expect_value="Узбекский сум")


def start_product_order(case, base, *, quantity, bonus_quantity, caption, unit_price=None, **selection):
    require_available(case, quantity, bonus_quantity=bonus_quantity)
    open_new_order(case.page)
    with allure.step(caption):
        enter_order_product(case, base, quantity=quantity, unit_price=unit_price, **selection)


def enter_order_product(case, base, *, quantity, unit_price=None, **selection):
    select_client_product(case.page, case.client, case.product, case.price_type, **selection)
    base.input(label="Кол-во", value=str(quantity), press_tab=True)
    if unit_price is not None:
        price = case.page.locator("smt-table:visible .smt-data-row [data-smt-col-key=price]").first
        expect(price).to_have_text(unit_price)


def expect_selected_promotions(page, count):
    expect(page.locator("article [role='switch'][aria-checked='true']")).to_have_count(count)


def select_promotions(case, base, *keys, verify=False):
    for key in keys:
        switch = promotion_card(case.page, case.promotions[key]["name"]).get_by_role("switch")
        if verify:
            base.checkbox(locator=switch, expect_checked=True)
        else:
            base.checkbox(locator=switch, checked=True)


def check_saved_total(case, base, total, caption):
    base.form_view(label="Сумма заказа", expect_value=total, remove_spaces=True)
    actual = base.form_view(label="Сумма заказа", return_value=True, remove_spaces=True)
    case.check(caption, total, actual)


def fill_promoted_cash_draft(case, base, *, promotions, total, discount):
    select_promotions(case, base, *promotions)
    expect_selected_promotions(case.page, len(promotions))
    fill_cash_order_summary(base, total=total, discount=discount, reference=case.reference, status="Черновик")
