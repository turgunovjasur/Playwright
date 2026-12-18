"""F06 · Verify the available request quantity in a second order form, without saving it."""
import allure

from tests.regression.helpers.preparation.stock_guard import require_available
from tests.regression.helpers.retry.reconcile import is_retry
from tests.regression.helpers.retry.state import RetryBlocked
from tests.regression.test_orders.helpers.flows.order import open_new_order, open_order_summary, save_order_by_reference
from tests.regression.test_orders.helpers.flows.mixed_units import check_line, open_saved
from tests.regression.test_orders.helpers.flows.order_status import cancel_order
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.regression.test_orders.test_requests.business_cases.order_request import create_request
from tests.shared.report_exports import export_rows, records
from tests.shared.tabs import named_tab


def _select_request(page, case, expected):
    base = OrderPage(page)
    open_new_order(page)
    base.b_input(label="Заявка", value=case.reference)
    base.b_input(label="Клиент", expect_value=case.client)
    base.click(name="Далее", exact=True)
    table = page.locator("smt-table:visible").first
    base.b_input(placeholder="Выберите...", root=table, expect_value=case.product)
    base.text("Основной склад", case.price_type, root=table)
    base.input(label="Кол-во", expect_value=str(expected))
    return base


def run_partial_request(case):
    """1. Bitta ariza. 2. Qisman sarflash. 3. Bekor qilish va qoldiqni o‘qish."""
    if is_retry():
        raise RetryBlocked("Qisman bajarilgan arizani takroran saqlamang. Yangi guruh kerak.")
    page = case.page
    require_available(case, 10)
    request_id = create_request(case, quantity=10)
    with allure.step(f"1 - {request_id} arizasidan o‘n dona o‘rniga olti dona saqlash"):
        base = _select_request(page, case, 10)
        base.input(label="Кол-во", value="6", press_tab=True)
        open_order_summary(page, expected_total=42000)
        base.b_input(label="Тип оплаты", value="Наличные деньги", clear=True)
        base.input(label="Номер товарно-транспортной накладной", value=case.reference)
        base.ui_select(label="Статус", value="Черновик")
        oid = save_order_by_reference(page, case.reference)
        case.remember_order(oid)
        open_saved(case, {"id": oid, "reference": case.reference})
        check_line(case, case.product, case.price_type, quantity=6, price=7000, discount=0, net=42000)
    with allure.step("2 - Boshqa oynada shu arizadan yana 4 dona olish mumkin"):
        with named_tab(page, "remaining-request") as second:
            _select_request(second, case, 4)
    with allure.step("3 - Ariza hisobotida aynan bitta 6 donali buyurtma bog‘langan"):
        base.navigate_to(tab="Продажа", name="Отчет по заявкам")
        base.expect_page(heading="Отчет по заявкам", url="order_request_report")
        # The report defaults to completed requests. A partial draft is still in progress.
        active = page.get_by_text("В процессе", exact=True)
        if not active.is_visible():
            base.click(locator=page.get_by_text("Завершен", exact=True))
            base.click(locator=active)
            page.keyboard.press("Escape")
        base.text("В процессе")
        fields = ("ID Заявки", "ID Заказа", "Клиент", "ТМЦ", "Количество по заявке", "Количество по Заказу",
                  "Статус заявки", "Статус заказа")
        rows = records(export_rows(page, "EXCEL"), fields)
        case.check("Ariza, yagona buyurtma, mijoz, mahsulot va miqdorlar",
                   [[int(request_id), int(oid), case.client, case.product, 10, 6, "В процессе", "Черновик"]],
                   [[r[field] for field in fields] for r in rows if r["ID Заявки"] == int(request_id)])
    with allure.step("4 - Qoralama bekor qilingach 10 donaning hammasi qayta tanlanadi"):
        cancel_order(page, order_id=oid, client=case.client, amount="42000")
        with named_tab(page, "restored-request") as fresh:
            _select_request(fresh, case, 10)
