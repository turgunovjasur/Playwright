"""F03 · Repeat confirmation, stale edit, and a response lost after the server saves."""
import re
from dataclasses import replace

import allure
from playwright.sync_api import expect

from tests.test_orders.helpers.flows.order import ORDER_EDIT_SAVE
from tests.runners.helpers.preparation.stock_guard import require_available
from tests.runners.helpers.retry.reconcile import endpoint_path, is_retry, ui_row
from tests.runners.helpers.retry.state import RetryBlocked
from tests.test_orders.helpers.flows.mixed_units import check_line, open_saved, start_goods
from tests.test_orders.helpers.flows.order import open_order_summary, product_loaded, reopen_order_goods, save_edited_order
from tests.test_orders.helpers.navigation import OrderPage
from tests.shared.tabs import named_tab


def _only_order(page, reference):
    row = ui_row(page, "trade/tdeal/order/order_list:table", ["deal_id", "delivery_number"],
                 "delivery_number", reference)
    if not row:
        raise AssertionError(f"TTN {reference} ro‘yxatda topilmadi")
    return str(row["deal_id"])


def _check_card(case, order, quantity):
    base = open_saved(case, order)
    base.form_view(label="Сумма заказа", expect_value=str(quantity * 7000), remove_spaces=True)
    check_line(case, case.product, case.price_type, quantity=quantity, price=7000, discount=0, net=quantity * 7000)
    return base


def _double_confirm(case):
    page = case.page
    base = OrderPage(page)
    with product_loaded(page, case.baseline["product_id"], case.baseline["price_type_id_uzb"]):
        start_goods(case)
    base.input(label="Кол-во", value="10", press_tab=True)
    open_order_summary(page, expected_total=70000)
    base.b_input(label="Тип оплаты", value="Перечисление")
    base.input(label="Номер товарно-транспортной накладной", value=case.reference)
    base.ui_select(label="Статус", value="Черновик")
    base.click(name="Сохранить", exact=True)
    # confirm_biruni issues a single click. This case specifically exercises two clicks.
    expect(page.get_by_text("Сохранить?", exact=True)).to_be_visible()
    page.get_by_role("button", name=re.compile(r"^да$", re.I)).dblclick()
    base.expect_page(heading="Заказы", url="order_list")
    oid = _only_order(page, case.reference)
    case.remember_order(oid)
    return {"id": oid, "reference": case.reference}


def _lose_reply(page, base, note):
    def edit(url):
        return endpoint_path(url) == ORDER_EDIT_SAVE

    responses = []

    def disconnect(route):
        # Forward just this UI request once. Drop the reply only in this tab.
        response = route.fetch(max_retries=0, max_redirects=0)
        try:
            responses.append(response.status)
        finally:
            response.dispose()
            route.abort("failed")

    reopen_order_goods(page)
    open_order_summary(page, expected_total=77000)
    base.input(label="Примечание", value=note, press_tab=True)
    base.click(name="Сохранить", exact=True)
    page.route(edit, disconnect)
    try:
        with page.expect_event("requestfailed", predicate=lambda req: edit(req.url)):
            base.confirm_biruni("Сохранить?")
    finally:
        page.unroute(edit, disconnect)
    if responses != [200]:
        raise AssertionError(f"Saqlash javobi uzilishidan oldin bitta HTTP 200 kutilgan, amalda {responses}")


def run_repeat_save(case):
    """1. Bitta ID. 2. Saqlangan miqdor ustuvor. 3. Javobi uzilgan izohni boshqa oynada o‘qish."""
    if is_retry():
        raise RetryBlocked("Javobi uzilgan saqlashni takrorlamang. Yangi TTNli mustaqil sinov kerak.")
    require_available(case, 11)
    with allure.step("1 - 10 donali qoralamani ikki marta bosib tasdiqlash"):
        order = _double_confirm(case)
        first = _check_card(case, order, 10)
    with named_tab(case.page, "stale-editor") as second:
        other = replace(case, page=second)
        with allure.step("2 - Bir xil nusxani ikkita oynada tahrirlash uchun ochish"):
            stale = _check_card(other, order, 10)
            for page in (case.page, second):
                reopen_order_goods(page)
            open_order_summary(second, expected_total=70000)
            stale.input(label="Примечание", value="old-" + case.reference, press_tab=True)
        with allure.step("3 - Birinchi oynada 11 dona saqlash. Eskisidan 10 donani qayta yozishga urinish"):
            first.input(label="Кол-во", value="11", press_tab=True)
            open_order_summary(case.page, expected_total=77000)
            save_edited_order(case.page, order["id"], case.reference)
            stale.click(name="Сохранить", exact=True)
            stale.confirm_biruni("Сохранить?")
            stale.close_biruni_alert("A02-16-145")
            _check_card(case, order, 11)
    with named_tab(case.page, "lost-reply") as lost:
        with allure.step("4 - Izoh saqlangach, server javobini shu oynaga yetkazmaslik"):
            editor = _check_card(replace(case, page=lost), order, 11)
            note = "new-" + case.reference
            _lose_reply(lost, editor, note)
    with allure.step("5 - Asosiy oynada saqlangan yangi izoh, 11 dona, 77 000 so‘m va yagona ID"):
        case.check("TTN faqat asl buyurtmaga tegishli", order["id"], _only_order(case.page, case.reference))
        _check_card(case, order, 11)
        reopen_order_goods(case.page)
        open_order_summary(case.page, expected_total=77000)
        first.input(label="Примечание", expect_value=note)
