"""Order payment UI gatewaylari; biznes summalari va kutilmalar leaflarda.

A2 evidence: order-full-20261026/904-offset5000-settled-before-post.txt,
order-promotions-20261030/575-period572089-partial-offset5000-target.txt,
286-stacking-cashin5000-before-post-offset-off.txt va
289-cashin5000-posted-view-id.txt (abgular test artefaktlari).
Status triggeri 191-weight-shipped-list.txtda «Изменить статус»;
184-copy-status-new-confirm.txtda oddiy status tasdig'i qayd etilgan.
Status menyusi, cashin va offset kataklari 02.11.2026 runner/debug ijrosida
UI orqali tekshirildi; qayta foydalanishda exact ID va summa tekshiriladi.
Legacy locator fallback yoki API biznes amali yo'q.
"""

import re
from contextlib import contextmanager
from decimal import Decimal
from types import SimpleNamespace
from urllib.parse import parse_qs, urlparse, urlencode

import allure
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import expect

from tests.runners.helpers.session_recovery.controller import resolve_table_response
from tests.shared.grid_columns import require_single_page, grid_columns
from tests.test_orders.helpers.navigation import (
    close_client_payment,
    open_client_payments,
    open_order_list,
    open_order_view,
    OrderPage,
)
from tests.shared.amounts import parse_amount
from tests.shared.navigation import open_form_from_list
from tests.shared.tabs import in_named_tab, named_tab, reload_read_only_page
from tests.shared.list_search import find_list_record, search_list_by_field

CURRENCY = "Узбекский сум"
DEBTS = "anor/mdeal/order/offset/offset_detail_list"


@contextmanager
def debt_table_loaded(page):
    """Wait for the detail grid's data response before reading its visible state."""
    def matches(response):
        return (urlparse(response.url).path.endswith("/" + DEBTS + ":table")
                and response.request.method == "POST"
                and "column" in response.request.post_data_json.get("p", {}))

    loaded = SimpleNamespace()
    with page.expect_response(matches) as pending:
        yield loaded
    loaded.value = resolve_table_response(page, pending.value)
    if loaded.value.status != 200:
        raise AssertionError(f"Qarzlar ro‘yxatini yuklash HTTP {loaded.value.status}")
    loaded.value.finished()


def _amount(value):
    """Decimal('63000.00')ni UI uchun 63000 ko'rinishida beradi."""
    return format(Decimal(value).normalize(), "f")


def search_order_by_id(page, order_id, *, fields=None, id_field="deal_id"):
    """Search the current order grid, including its exact ID field in the server filter."""
    labels = {"id": "ИД заказа", **(fields or {})}
    grid_columns(page, labels)
    base = OrderPage(page)
    table = urlparse(page.url).path.rsplit("/", 1)[-1]
    search_list_by_field(base, table, id_field, order_id, setting_label="ИД заказа")
    # Enabling search may save a new layout. Read current column positions.
    return grid_columns(page, labels)


@in_named_tab("settlement")
def read_settlement(page, client):
    """Aynan klient/UZS agregatlarini o'qiydi; boshqa valyutani nol demaydi."""
    base = OrderPage(page)
    fields = {"client": "Клиент", "currency": "Валюта", "debt": "Задолженность",
              "prepayment": "Предоплата", "open_order": "Заказ",
              "booked_prepayment": "Забронированная предоплата", "balance": "Баланс"}
    with allure.step("Klient o'zaro hisob-kitoblari ro'yxatini ochish"):
        if not urlparse(page.url).path.endswith("/anor/mdeal/order/offset/offset_list"):
            base.navigate_to(tab="Продажа", name="Взаиморасчеты с клиентами")
        base.expect_page(heading="Взаиморасчеты с клиентами", url="offset_list")
    with allure.step("Aynan klient va UZS bo'yicha boshlang'ich/joriy balansni o'qish"):
        # Some grid layouts omit the refresh control. Only this read-only
        # list may be reloaded, and only when its query would be deduplicated.
        refresh = page.locator('main smt-data-table-menu smt-button-group-item[smtvalue="reload"] button').first
        query = page.locator("main input[type='search']:visible").first
        if not refresh.is_visible() and query.input_value() == client:
            reload_read_only_page(page, page.url)
            base.expect_page(heading="Взаиморасчеты с клиентами", url="offset_list")
            if query.input_value() == client:
                base.grid_controller(search="")
        cols = grid_columns(page, fields, search_name="Клиент")
        search_list_by_field(base, "offset_list", "person_name", client)
        base.wait_for_loader()
        if not base.grid(client, return_bool=True):
            base.grid(state="empty")
            return {key: Decimal("0") for key in fields if key not in {"client", "currency"}}
        row = base.grid(re.compile(rf"(?=.*{re.escape(client)})(?=.*{re.escape(CURRENCY)}).*", re.DOTALL))
        expect(base.grid_cell(row, cols["client"])).to_have_text(client)
        expect(base.grid_cell(row, cols["currency"])).to_have_text(CURRENCY)
        # Offset list nol summani bo'sh katak bilan ko'rsatadi (return kreditidan
        # keyingi UI va footer bilan tasdiqlangan). Faqat shu jadvalda bo'sh
        # summa 0; umumiy parse_amount boshqa noto'g'ri qiymatlarni rad etadi.
        result = {}
        for key in fields:
            if key in {"client", "currency"}:
                continue
            value = base.grid_cell(row, cols[key], return_value=True).strip()
            result[key] = parse_amount(value) if value else Decimal("0")
        return result


def open_debt_details(page, client):
    """Hozirgi settlement listdan exact klient/UZS qarz detallariga o'tish."""
    base = OrderPage(page)
    with allure.step("Klientning UZS qarz detallarini ochish"):
        base.grid(re.compile(rf"(?=.*{re.escape(client)})(?=.*{re.escape(CURRENCY)}).*", re.DOTALL), click=True)
        base.click(name="Детали", exact=True)
        base.expect_page(heading="Детали задолженности", url="offset_detail_list")


def _check_zero_debt_detail(case, page, reserved_order_id, open_amount):
    base = OrderPage(page)
    scope = {"person_id": case.client_id, "currency_id": str(case.baseline["currency_id_uzb"])}
    with debt_table_loaded(page) as initial:
        base.open_route(DEBTS + "?" + urlencode(scope), heading="Детали задолженности")
    response = initial.value

    # The dialog shell appears before its filter controls finish loading.
    # Reload restores the defaults, so verify the grid response to Apply itself.
    if response.request.post_data_json["p"].get("filter"):
        base.grid_controller(open_filter=True)
        dialog = page.get_by_role("dialog")
        removable = dialog.get_by_role("button", name=re.compile(r"^Удалить фильтр "))
        expect(removable.first).to_be_visible()
        for button in reversed(removable.all()):
            button.click()
        expect(removable).to_have_count(0)
        with debt_table_loaded(page) as applied_query:
            dialog.get_by_role("button", name="Применить", exact=True).click()
        expect(dialog).to_be_hidden()
        response = applied_query.value
    request = response.request.post_data_json
    case.check("Jadval so‘rovidagi mijoz va valyuta", scope, {key: str(request["d"][key]) for key in scope})
    applied = request["p"].get("filter", [])
    case.check("Qarz sanasi, status yoki buyurtma bo‘yicha qo‘shimcha cheklovlar", [],
               applied[1] if applied and applied[0] == "and" else applied)
    result = response.json()
    if reserved_order_id is not None:
        # Доставлен orders appear in detail as booked, before they become debt in Архив.
        case.check("Qarz tafsilotida faqat bitta band qilingan buyurtma", (1, 1),
                   (int(result["count"]), len(result["data"])))
        row = dict(zip(request["p"]["column"], result["data"][0], strict=True))
        case.check("Band qilingan buyurtma, mijoz, valyuta, summa va avans",
                   (str(reserved_order_id), scope["person_id"], scope["currency_id"], "B", open_amount, Decimal(0)),
                   (row["deal_id"], row["person_id"], row["currency_id"], row["base_status"],
                    parse_amount(row["debt_amount"]), parse_amount(row["advance_amount"])))
        base.grid(case.client, str(reserved_order_id), CURRENCY, "Забронировано")
        return
    case.check("Barcha muddatlar bo‘yicha mijozning UZS qarz qatorlari", (0, []),
               (int(result["count"]), result["data"]))
    base.grid(state="empty")
    expect(page.locator("main:visible .smt-data-row")).to_have_count(0)


def read_debts(case, *, settlement, reserved_order_id=None, expected_status=None):
    """Read the client's UZS debt detail, including after its summary row disappears."""
    with named_tab(case.page, "settlement") as page:
        client = case.client
        base = OrderPage(page)
        if settlement["debt"] == 0:
            # A fully settled client can disappear from the summary. The same detail
            # page remains accessible by the person and currency IDs from setup.
            with allure.step("Umumiy qarz nol bo‘lganda mijozning UZS qarz tafsilotini qayta ochish"):
                _check_zero_debt_detail(case, page, reserved_order_id, settlement["open_order"])
            return {}
        open_debt_details(page, client)
        with allure.step("Klientning barcha mavjud order qarzlarini ID va summa bilan qayd etish"):
            fields = {"id": "ИД заказа", "debt": "Сумма задолженности", "client": "Клиент", "currency": "Валюта"}
            if expected_status is not None:
                fields["status"] = "Статус"
            cols = grid_columns(page, fields)
            base.grid_controller(search="")
            require_single_page(base, limit=1000)
            rows = page.locator("smt-data-table:visible .smt-data-row")
            result = {}
            for row in rows.all():
                expect(base.grid_cell(row, cols["client"])).to_have_text(client)
                expect(base.grid_cell(row, cols["currency"])).to_have_text(CURRENCY)
                if expected_status is not None:
                    expect(base.grid_cell(row, cols["status"])).to_have_text(expected_status)
                order_id = base.grid_cell(row, cols["id"], return_value=True).strip()
                if not order_id.isdigit() or order_id in result:
                    raise AssertionError(f"Qarz snapshotida noto'g'ri/takroriy order ID: {order_id}")
                result[order_id] = parse_amount(base.grid_cell(row, cols["debt"], return_value=True))
            if sum(result.values(), Decimal("0")) != settlement["debt"]:
                raise AssertionError(f"Detail qarzlari agregatga teng emas: {result}; {settlement}")
            return result


def _open_saved_order(page, base, view_url, order_id):
    for attempt in (1, 2):
        step = (f"Saqlangan order {order_id} sahifasini ochish" if attempt == 1 else
                f"Sahifa yuklanmadi: order {order_id} ni bir marta qayta ochish")
        with allure.step(step):
            try:
                page.goto(view_url)
            except PlaywrightError as error:
                timed_out = isinstance(error, PlaywrightTimeoutError) or "net::ERR_TIMED_OUT" in str(error)
                if attempt == 2 or not timed_out:
                    raise
                continue

            try:
                base.expect_page(heading="Заказ / Просмотр", url="order_view")
            except (AssertionError, PlaywrightTimeoutError) as error:
                if attempt == 2 or page.url != view_url:
                    raise
                gate = getattr(error, "_smartup_expectation_gate", None)
                if gate == "heading":
                    # A populated page with the wrong heading is a real mismatch.
                    if not page.evaluate("() => !document.body?.innerText.trim()"):
                        raise
                elif gate != "loader":
                    raise
                continue
            return


def change_order_status(page, order_id, *, current, target):
    """Exact ID/current status → UI action → freshly opened saved target status."""
    base = OrderPage(page)
    from tests.runners.helpers.retry.reconcile import is_retry, allow_absent_ui_write
    if is_retry():
        with allure.step("Retry: orderning amaldagi statusini o‘qish"):
            open_order_view(base, order_id)
            base.form_view(label="ИД заказа", expect_value=str(order_id))
            actual = base.form_view(label="Статус", return_value=True).strip()
            if actual == target:
                return
            if actual != current:
                raise AssertionError(f"Order statusi {actual}; {current} yoki {target} kutilgan. Status qayta o‘zgartirilmadi")
            allow_absent_ui_write("trade/tdeal/order/order_list:change_status", identity={"deal_id": str(order_id)})
    with allure.step(f"Order {order_id} uchun ro'yxatni ochish"):
        open_order_list(base)
        columns = search_order_by_id(page, order_id, fields={"status": "Статус"})
        row = base.grid(order_id)
        expect(base.grid_cell(row, columns["id"])).to_have_text(order_id)
        expect(base.grid_cell(row, columns["status"])).to_have_text(current)
        # Derive the known sibling A2 view route from the observed list URL.
        parsed = urlparse(page.url)
        if not parsed.path.endswith("/order_list") or not str(order_id).isdigit():
            raise ValueError("Order status readback uchun list route va raqamli ID kerak")
        view_url = parsed._replace(
            path=parsed.path.removesuffix("order_list") + "order_view",
            query="deal_id=" + str(order_id), fragment="",
        ).geturl()
    with allure.step(f"Order {order_id}: {current} → {target}"):
        request_status_change(base, row, target)
        base.wait_for_loader()
        if target == "Архив":
            base.grid(state="empty")
        else:
            row = base.grid(order_id)
            expect(base.grid_cell(row, columns["status"])).to_have_text(target)
    with allure.step(f"Order {order_id} viewini qayta ochib {target} statusini tekshirish"):
        _open_saved_order(page, base, view_url, order_id)
        base.form_view(label="ИД заказа", expect_value=order_id)
        base.form_view(label="Статус", expect_value=target)


def fill_cashin(page, *, client, number, amount, order_id=None, auto_offset=False, expected_balance=None):
    """To‘lovni ro‘yxatdan ochish va saqlashdan oldin to‘ldirish."""
    base = OrderPage(page)
    amount_text = _amount(amount)
    with allure.step("Yangi kassa kirimi formasini ochish"):
        open_form_from_list(base.page, heading="Оплата от клиента / Создание", url=re.compile(r"cashin(?:\+|%2[bB])add"))
    note = f"Order {order_id}; payment {number}" if order_id else f"Order oldidan avans {number}"
    with allure.step(f"{number}: {amount_text} so‘m kirimni to‘ldirish"):
        base.input(label="Номер оплаты", value=number)
        base.b_input(label="Валюта", value=CURRENCY, clear=True)
        base.b_input(label="Клиент", value=client)
        if expected_balance is not None:
            base.form_view(label="Баланс", expect_value=_amount(expected_balance), remove_spaces=True)
        base.input(label="Сумма", value=amount_text, press_tab=True)
        base.b_input(label="Тип оплаты", value="Наличные деньги")
        base.b_input(label="Касса", value="Основная касса")
        # None verifies the initially unchecked option without toggling it.
        if auto_offset is not None:
            base.checkbox(label="Провести взаимозачёт", checked=auto_offset)
        base.checkbox(label="Провести взаимозачёт", expect_checked=bool(auto_offset))
        if auto_offset:
            for label in ("По договору", "По типу оплаты", "По проекту"):
                base.checkbox(label=label, checked=True)
            base.checkbox(label="С учётом консигнации", checked=False)
        base.input(label="Примечание", value=note)


def post_cashin(page, *, client, number, amount, order_id=None, auto_offset=False, expected_balance=None):
    """Unique cashin UI orqali o'tkazilib ID/view qiymatlari qayta o'qiladi."""
    base = OrderPage(page)
    amount_text = _amount(amount)
    with allure.step("Klient to'lovlari ro'yxatini ochish"):
        open_client_payments(base)
    from tests.runners.helpers.retry.reconcile import is_retry, ui_row, allow_absent_ui_write
    grid_columns(page, {"number": "Номер оплаты"}, search_name="Номер оплаты")
    existing = find_list_record(base, "cashin_list", "cashin_number", number)
    if is_retry():
        confirmed = ui_row(page, "trade/tcs/cashin_list:table",
                           ["cashin_id", "cashin_number", "amount", "client_name", "posted"],
                           "cashin_number", number, document_kind="cashin")
        if existing and (not confirmed or str(existing["cashin_id"]) != str(confirmed["cashin_id"])):
            raise AssertionError("Qidiruv natijasidagi to‘lov IDsi serverda tasdiqlanmadi")
        existing = confirmed
        if not existing:
            allow_absent_ui_write("trade/tcs/cashin+add$save_post", identity={"cashin_number": number})
    if existing:
        if (parse_amount(existing["amount"]) != Decimal(amount)
                or existing["client_name"] != client or existing["posted"] != "Y"):
            raise AssertionError("Mavjud kirim klienti, summasi yoki posted holati mos emas; yangi kirim yaratilmadi")
        base.open_route("trade/tcs/cashin_view?cashin_id=" + str(existing["cashin_id"]),
                        heading="Оплата от клиента / Просмотр")
    else:
        fill_cashin(page, client=client, number=number, amount=amount, order_id=order_id,
                    auto_offset=auto_offset, expected_balance=expected_balance)
        with allure.step("Kassa kirimini o'tkazish"):
            base.click(name="Провести", exact=True)
            base.confirm_biruni("Провести?")
            base.expect_page(heading="Оплата от клиента / Создание", url=re.compile(r"cashin(?:\+|%2[bB])add"))
        with allure.step("O'tkazilgan own to'lovni raqami bilan listdan topish"):
            close_client_payment(base)
            number_col = grid_columns(page, {"number": "Номер оплаты"}, search_name="Номер оплаты")["number"]
            base.grid_controller(search=number)
            expect(page.locator("smt-data-table:visible .smt-data-row")).to_have_count(1)
            row = base.grid(number, client, click=True)
            expect(base.grid_cell(row, number_col)).to_have_text(number)
    with allure.step("Cashin view orqali ID, klient, summa va Проведен holatini tekshirish"):
        if not existing:
            base.click(name="Просмотр", exact=True)
        base.expect_page(heading="Оплата от клиента / Просмотр", url="cashin_view")
        cashin_id = parse_qs(urlparse(page.url).query)["cashin_id"][0]
        from tests.runners.helpers.retry.reconcile import confirm_entity
        confirm_entity("cashin", number, cashin_id)
        base.form_view(label="ИД оплаты", expect_value=cashin_id)
        base.form_view(label="Номер оплаты", expect_value=number)
        base.form_view(label="Клиент", expect_value=client)
        base.form_view(label="Валюта", expect_value=CURRENCY)
        base.form_view(label="Проведено", expect_value="Проведен")
        actual_amount = base.form_view(label="Сумма", return_value=True)
        if parse_amount(actual_amount) != Decimal(amount):
            raise AssertionError(f"Cashin summa: expected={amount_text}; actual={actual_amount}")
        confirm_entity("cashin", number, cashin_id, verified=True)
        return {"id": cashin_id, "number": number, "amount": amount_text, "order_id": order_id}


def allocate_to_order(case, *, order_id, amount, remaining_debt):
    """Qarz detailidan faqat exact orderga berilgan summani ajratish.

Bu forma cashin tanlatmaydi. Consumer boshlang'ich prepayment=0 va yangi
cashinning yagona mablag' ekanini oldin isbotlashi shart.
"""
    with named_tab(case.page, "settlement") as page:
        client = case.client
        base = OrderPage(page)
        from tests.runners.helpers.retry.state import ACTIVE, digest, RetryBlocked
        from tests.runners.helpers.retry.reconcile import is_retry, allow_absent_ui_write
        journal = ACTIVE.get()
        operation = "offset:" + digest({"order_id": str(order_id), "amount": str(amount), "before": str(remaining_debt)})
        if is_retry():
            settlement = read_settlement(page, client)
            debts = read_debts(case, settlement=settlement)
            actual = debts.get(str(order_id), Decimal("0"))
            prior = journal.source.get("operations", {}).get(operation)
            # Only reconcile the exact installment acknowledged in the first
            # attempt. An order can have several separate offset payments.
            requests = [
                op
                for op in journal.source.get("operations", {}).values()
                if op.get("transport") == "ui" and op.get("endpoint") == "anor/mdeal/order/offset/offset$post"
                and (op.get("logical_key") == operation or
                     not op.get("logical_key") and (not op.get("identity") or op["identity"] == {"deal_id": str(order_id)}))
            ]
            acknowledged = (len(requests) == 1 and requests[0].get("logical_key") == operation
                            and requests[0].get("http_status") == 200 and requests[0].get("empty_success")
                            and requests[0].get("send_count", 1) == 1)
            if prior and acknowledged and actual == Decimal(remaining_debt) - Decimal(amount):
                offset_id = verify_order_offset(case, order_id=order_id, amount=amount,
                                                match_installment=True)
                journal.confirm(operation, entity_id=offset_id, reused=True)
                return
            if prior or requests:
                raise RetryBlocked("Oldingi qarz yopish amali yuborilgan bo‘lishi mumkin; transaction ID bilan tasdiqlanmaguncha qarz o‘zgarmagan bo‘lsa ham ikkinchi to‘lov yuborilmaydi")
            if actual != Decimal(remaining_debt):
                raise RetryBlocked("Order qarzi oldingi yoki tasdiqlangan keyingi holatga mos emas; pul ikkinchi marta ajratilmadi")
            read_settlement(page, client)
        # Bind every real POST, including the first attempt, to this exact installment.
        allow_absent_ui_write("anor/mdeal/order/offset/offset$post", identity={"deal_id": str(order_id)}, operation=operation)
        if journal:
            journal.intent(operation, order_id=str(order_id), amount=str(amount), before=str(remaining_debt), transport="logical")
        # Consumer read_settlementdan so'ng chaqiradi; client-wide autoOffset yo'q.
        open_debt_details(page, client)
        with allure.step(f"Order {order_id} uchun predoplata hisob-kitobini ochish"):
            id_col = grid_columns(page, {"id": "ИД заказа"})["id"]
            row = base.grid(order_id, click=True)
            expect(base.grid_cell(row, id_col)).to_have_text(order_id)
            base.click(name="Перерасчет", exact=True)
            base.expect_page(heading="Взаиморасчет по предоплате", url=re.compile(r"/offset/offset(?:[?#]|$)"))
        with allure.step(f"Faqat order {order_id} uchun {amount} so'mni ajratish"):
            cols = grid_columns(page, {"id": "ИД заказа", "client": "Клиент",
                                   "debt": "Сумма задолженности", "amount": "Сумма взаиморасчета"})
            # Exact detail action faqat tanlangan orderni ochishi talab qilinadi.
            rows = page.locator("smt-data-table:visible .smt-data-row")
            expect(rows).to_have_count(1)
            row = base.grid(order_id)
            expect(base.grid_cell(row, cols["id"])).to_have_text(order_id)
            expect(base.grid_cell(row, cols["client"])).to_have_text(client)
            actual = parse_amount(base.grid_cell(row, cols["debt"], return_value=True))
            if actual != remaining_debt:
                raise AssertionError(f"Offset oldidagi own order qarzi: {actual}, expected={remaining_debt}")
            # Evidence confirms one editable amount in this column; no ng-model.
            amount_input = base.grid_cell(row, cols["amount"]).locator("input").filter(visible=True)
            expect(amount_input).to_have_count(1)
            base.input(locator=amount_input, value=_amount(amount), press_tab=True)
        with allure.step("Exact order bo'yicha hisob-kitobni o'tkazish"):
            base.click(name="Провести", exact=True)
            base.expect_page(heading="Детали задолженности", url="offset_detail_list")
        if journal:
            journal.complete(operation)


def verify_order_offset(case, *, order_id, amount, match_installment=False):
    """Bitta hisob-kitobli yangi klientning real tarix qatorini orderga bog'laydi."""
    page = case.page
    base = OrderPage(page)
    with allure.step("Klient hisob-kitoblari tarixini ochish"):
        base.open_route("anor/mdeal/order/offset/offset_history_list", heading="История взаиморасчетов")
    with allure.step("Yagona tarix qatoridagi order IDsi, klient, valyuta va summani tekshirish"):
        columns = grid_columns(page, {
            "order": "ИД заказа", "offset": "ИД взаиморасчета", "client": "Клиент",
            "currency": "Валюта", "amount": "Сумма",
        }, search_name="Клиент")
        base.grid_controller(search=case.client)
        # Wait for the new client's row before counting. The previous results may still be visible.
        rows = page.locator("smt-data-table:visible .smt-data-row")
        base.grid(case.client)
        if match_installment:
            matches = [
                candidate for candidate in rows.all()
                if base.grid_cell(candidate, columns["order"], return_value=True).strip() == str(order_id)
                and base.grid_cell(candidate, columns["client"], return_value=True).strip() == case.client
                and base.grid_cell(candidate, columns["currency"], return_value=True).strip() == CURRENCY
                and parse_amount(base.grid_cell(candidate, columns["amount"], return_value=True)) == Decimal(amount)
            ]
            case.check("Aynan shu order va summaga tegishli yagona hisob-kitob", 1, len(matches))
            row = matches[0]
        else:
            expect(rows).to_have_count(1)
            row = base.grid(case.client, str(order_id))
        expect(base.grid_cell(row, columns["order"])).to_have_text(str(order_id))
        expect(base.grid_cell(row, columns["client"])).to_have_text(case.client)
        expect(base.grid_cell(row, columns["currency"])).to_have_text(CURRENCY)
        expect(page.get_by_role("button", name="Next pages", exact=True)).to_be_disabled()
        expect(page.get_by_role("button", name="Previous pages", exact=True)).to_be_disabled()
        offset_id = base.grid_cell(row, columns["offset"], return_value=True).strip()
        case.check("Hisob-kitob IDsi musbat", True, offset_id.isdecimal() and int(offset_id) > 0)
        actual_amount = base.grid_cell(row, columns["amount"], return_value=True)
        case.check("Orderga ajratilgan summa", Decimal(amount), parse_amount(actual_amount))
        return offset_id


def request_status_change(base, row, target):
    base.click(name="Изменить статус", exact=True, root=row)
    base.click(name=target, role="menuitem", exact=True)
    base.confirm_biruni(f"Изменить статус на {target}?")


def record_verified_offset(case, order_id, cashin_id, amount):
    offset_id = verify_order_offset(case, order_id=order_id, amount=amount)
    case.allocations[:] = [{
        "order_id": order_id, "cashin_id": cashin_id, "offset_id": offset_id,
        "amount": str(amount), "state": "verified_in_history",
    }]
    case.checkpoint()
