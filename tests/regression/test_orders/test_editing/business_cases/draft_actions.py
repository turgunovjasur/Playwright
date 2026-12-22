"""ORD-01..03. USD qoralamalari, tahrir va validatsiya."""
import allure
from playwright.sync_api import expect

from tests.regression.helpers.retry.reconcile import is_retry
from tests.regression.helpers.retry.state import RetryBlocked
from tests.regression.test_orders.helpers.flows.mixed_units import (
    check_line, open_saved, select_saved_order, start_goods,
)
from tests.regression.test_orders.helpers.flows.order import (
    existing_order, open_new_order, open_order_summary, reopen_order_goods,
    save_edited_order, save_order_by_reference, select_order_client, select_order_product,
)
from tests.regression.test_orders.helpers.flows.price_draft import check_edit_price
from tests.regression.test_orders.helpers.flows.settlement import change_order_status, search_order_by_id
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.shared.grid_columns import grid_columns
from tests.shared.list_search import search_list_by_field


TTN = "Номер товарно-транспортной накладной"


def _draft(case, quantity, note=None):
    base = OrderPage(case.page)
    start_goods(case)
    base.input(label="Кол-во", value=str(quantity), press_tab=True)
    open_order_summary(case.page, expected_total=quantity * 100)
    base.b_input(label="Тип оплаты", value="Наличные деньги", clear=True)
    base.ui_select(label="Статус", value="Черновик")
    base.input(label=TTN, value=case.reference)
    if note:
        base.input(label="Примечание", value=note, press_tab=True)
    identity = save_order_by_reference(case.page, case.reference)
    case.remember_order(identity)
    return {"id": identity, "reference": case.reference}


def _check_draft(case, order, quantity):
    with allure.step(f"Buyurtma {order['id']} kartasini ochib miqdor va summani tekshirish"):
        base = open_saved(case, order)
        base.form_view(label="Валюта", expect_value="Доллар США")
        base.form_view(label="Сумма заказа", expect_value=str(quantity * 100), remove_spaces=True)
        check_line(case, case.product, case.price_type, quantity=quantity, price=100, discount=0, net=quantity * 100)


def run_edit_metadata(case):
    """1. Ikki dona saqlash. 2. Miqdor, TTN va izohni almashtirish. 3. Shu IDni qayta ochish."""
    if is_retry():
        raise RetryBlocked("TTN almashgan bo‘lishi mumkin. Yangi qoralama takroran yaratilmaydi.")
    page, base = case.page, OrderPage(case.page)
    with allure.step("1. Ikki donalik 200 USD qoralama va dastlabki izoh"):
        order = _draft(case, 2, note="A-" + case.reference)
    _check_draft(case, order, 2)
    base.form_view(label="Рабочая зона", expect_value=case.room)
    base.form_view(label="Штат", expect_value=case.staff)
    base.form_view(label="Тип оплаты", expect_value="Наличные деньги")
    reopen_order_goods(page)
    with allure.step("2. Uch dona, yangi TTN va izohni birga saqlash"):
        check_edit_price(case, 100, quantity=2)
        base.input(label="Кол-во", value="3", press_tab=True)
        open_order_summary(page, expected_total=300)
        base.input(label=TTN, expect_value=case.reference)
        base.input(label="Примечание", expect_value="A-" + case.reference)
        order["reference"] = "E" + case.reference
        base.input(label=TTN, value=order["reference"])
        base.input(label="Примечание", value="B-" + case.reference, press_tab=True)
        save_edited_order(page, order["id"], order["reference"])
        case.workflow["edited_draft"] = order
        case.checkpoint()
    _check_draft(case, order, 3)
    reopen_order_goods(page)
    with allure.step("3. Yangi qiymatlar va o‘zgarmagan narx"):
        check_edit_price(case, 100, quantity=3)
        open_order_summary(page, expected_total=300)
        base.input(label=TTN, expect_value=order["reference"])
        base.input(label="Примечание", expect_value="B-" + case.reference)


def run_copy_discard(case):
    """1. Manba. 2. Nusxa. 3. Faqat nusxani o‘zgartirish. 4. Manba tahririni tashlash."""
    if is_retry():
        raise RetryBlocked("Nusxa yaratilgan bo‘lishi mumkin. Ikkinchi nusxa olinmaydi.")
    page, base = case.page, OrderPage(case.page)
    with allure.step("1. Alohida mijozga 100 USD buyurtma"):
        original = _draft(case, 1)
    _check_draft(case, original, 1)
    select_saved_order(case, original, "Заказы")
    with allure.step("2. Manba IDsi uchun nusxa olish oynasi"):
        base.click(name="Копировать", exact=True)
        dialog = page.get_by_role("dialog").filter(has=page.get_by_role("heading", name="Копировать заказ"))
        expect(dialog).to_be_visible()
        base.text(case.client, root=dialog)
    with allure.step("Nusxa saqlangach, mijoz bo‘yicha aynan ikki IDni topish"):
        base.click(name="Копировать", exact=True, root=dialog)
        expect(dialog).to_be_hidden()
        base.expect_page(heading="Заказы", url="order_list")
        cols = grid_columns(page, {"id": "ИД заказа", "client": "Клиент"}, search_name="Клиент")
        search_list_by_field(base, "order_list", "person_name", case.client)
        rows = page.locator("smt-data-table:visible .smt-data-row")
        expect(rows).to_have_count(2)
        ids = set()
        for row in rows.all():
            expect(base.grid_cell(row, cols["client"])).to_have_text(case.client)
            ids.add(base.grid_cell(row, cols["id"], return_value=True).strip())
        case.check("Ikki alohida ID", 2, len(ids))
        case.check("Asl ID saqlangan", True, original["id"] in ids)
        copy_id, = ids - {original["id"]}
        case.remember_order(copy_id)
    with allure.step("3. Nusxa kartasini ochish"):
        base.open_route(f"trade/tdeal/order/order_view?deal_id={copy_id}", heading="Заказ / Просмотр")
        base.form_view(label="ИД заказа", expect_value=copy_id)
        base.form_view(label="Клиент", expect_value=case.client)
        base.form_view(label="Статус", expect_value="Черновик")
        base.form_view(label="Сумма заказа", expect_value="100", remove_spaces=True)
    reopen_order_goods(page)
    copy = {"id": copy_id, "reference": "C" + case.reference}
    base.input(label="Кол-во", value="2", press_tab=True)
    open_order_summary(page, expected_total=200)
    base.input(label=TTN, value=copy["reference"])
    save_edited_order(page, copy_id, copy["reference"])
    _check_draft(case, copy, 2)
    _check_draft(case, original, 1)
    reopen_order_goods(page)
    with allure.step("4. Asl buyurtmada 9 dona kiritib, o‘zgarishlarni tashlash"):
        base.input(label="Кол-во", value="9", press_tab=True)
        base.click(name="Назад", exact=True)
        base.b_input(label="Клиент", expect_value=case.client)
        base.click(name="Закрыть", exact=True)
        base.confirm_biruni("Все не сохраненные данные будут потеряны")
        base.expect_page(heading="Заказ / Просмотр", url="order_view")
    _check_draft(case, original, 1)
    _check_draft(case, copy, 2)


def run_order_validation(case):
    """1. Tovarsiz. 2. Nol miqdor. 3. To‘lov turisiz saqlash. 4. To‘lov turi talab qilinadigan statuslar."""
    page, base = case.page, OrderPage(case.page)
    identity = existing_order(case)
    if not identity:
        open_new_order(page)
        select_order_client(page, case.client, room=case.room, staff=case.staff)
        with allure.step("1. Mahsulotsiz buyurtma keyingi qadamga o‘tmaydi"):
            base.click(name="Далее", exact=True)
            base.text("Название", "Кол-во")
            base.click(name="Далее", exact=True)
            base.close_biruni_alert("H02-ANOR279-004")
            base.text("Название", "Кол-во")
        with allure.step("2. Nol miqdor qabul qilinmaydi"):
            select_order_product(page, case.product, case.price_type)
            base.input(label="Кол-во", value="0", press_tab=True)
            base.click(name="Далее", exact=True)
            base.close_biruni_alert("H02-ANOR279-005")
            base.input(label="Кол-во", value="1", press_tab=True)
        with allure.step("3. Bir donalik qoralamani to‘lov turisiz saqlash"):
            open_order_summary(page, expected_total=100)
            base.b_input(label="Тип оплаты", clear=True, expect_value="")
            base.ui_select(label="Статус", value="Черновик")
            base.input(label=TTN, value=case.reference)
            identity = save_order_by_reference(page, case.reference)
    case.remember_order(identity)
    order = {"id": identity, "reference": case.reference}
    with allure.step("4. To‘lov turisiz qoralamani qayta ochish"):
        open_saved(case, order).form_view(label="Тип оплаты", expect_value="")
    for current, target in (("Черновик", "Новый"), ("Новый", "В обработке")):
        change_order_status(page, identity, current=current, target=target)
        base.form_view(label="Тип оплаты", expect_value="")
    with allure.step("5. Qayta ishlanayotgan buyurtmani ID bo‘yicha topish"):
        base.navigate_to(tab="Продажа", name="Заказы")
        base.expect_page(heading="Заказы", url="order_list")
        cols = search_order_by_id(page, identity, fields={"status": "Статус"})
        row = base.grid(identity, case.client)
        expect(base.grid_cell(row, cols["id"])).to_have_text(identity)
    for target in ("В ожидании", "Отгружен", "Доставлен", "Архив"):
        with allure.step(f"To‘lov turisiz «{target}»ga o‘tish rad etiladi"):
            expect(base.grid_cell(row, cols["status"])).to_have_text("В обработке")
            base.click(name="Изменить статус", exact=True, root=row)
            base.click(name=target, role="menuitem", exact=True)
            base.confirm_biruni(f"Изменить статус на {target}?")
            base.close_biruni_alert("A02-16-047", "Выберите тип оплаты!", identity)
    with allure.step("6. Rad etilgan urinishlardan keyin shu ID va status saqlangan"):
        open_saved(case, order, status="В обработке").form_view(label="Тип оплаты", expect_value="")
    change_order_status(page, identity, current="В обработке", target="Черновик")
    _check_draft(case, order, 1)
