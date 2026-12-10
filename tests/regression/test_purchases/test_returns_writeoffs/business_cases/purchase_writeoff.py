"""SCN-035. Save a customs purchase write-off and verify its pending warehouse balance."""
import re

import allure

from tests.regression.helpers.retry.checkpoints import reuse, verified
from tests.regression.test_orders.helpers.flows.settlement import _columns
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.regression.test_purchases.flows.receipts import guard_submit, lookup_prefill, post_purchase, check_stock
from tests.shared.list_search import search_list_by_field
from tests.shared.navigation import open_form_from_list


def purchase_writeoff(case):
    page, base = case.page, OrderPage(case.page)
    supplier = case.workflow["purchase_supplier"]
    lot = "W" + case.reference
    check_stock(case, 0)
    number = post_purchase(case, supplier, lot, status="На таможне")
    base.click(role="link", name="Списания при закупке", exact=True)
    base.expect_page(heading="Списания при закупке", url="purchase_writeoff_list")

    if not reuse("writeoff_saved"):
        with allure.step(f"Bojxonadagi {number} xarididan 2 dona hisobdan chiqarish"):
            with lookup_prefill(page, "purchase_writeoff+add:purchases") as candidates:
                open_form_from_list(page, heading="Списание при закупке (создание)",
                                    url=re.compile(r"purchase_writeoff(?:%2[Bb]|\+)add"))
            if len(candidates.value.json()["data"]) != 1:
                base.b_input(label="Покупка", search_text=number, exact=False,
                             option_contains=(supplier,), stop_after_select=True)
            base.b_input(label="Покупка", expect_value=number)
            base.input(label="Поставщик", expect_value=supplier)
            base.input(label="Номер списания", value=case.reference)
            columns = _columns(page, {"purchased": "Кол-во закупа", "quantity": "Кол-во"})
            row = base.grid(lot, "Товар")
            base.grid_cell(row, columns["purchased"], expect_value="10")
            cell = base.grid_cell(row, columns["quantity"])
            base.input(locator=cell.get_by_role("textbox"), value="2", press_tab=True)
            base.grid_cell(row, columns["quantity"], expect_value="2")
            guard_submit("purchase_writeoff", case.reference)
            base.click(name="Сохранить", exact=True)
            base.confirm_biruni("Сохранить?")
            base.expect_page(heading="Списания при закупке", url="purchase_writeoff_list")
            verified("writeoff_saved")

    with allure.step("Saqlangan hujjatdagi xarid, partiya va miqdorni qayta o‘qish"):
        columns = _columns(page, {"number": "Номер"}, search_name="Номер")
        search_list_by_field(base, "purchase_writeoff_list", "writeoff_number", case.reference)
        record = base.grid(case.reference, number, supplier, "Новое")
        base.grid_cell(record, columns["number"]).click()
        base.click(name="Просмотреть", exact=True)
        base.expect_page(heading="Списания при закупке (просмотр)", url="purchase_writeoff_view")
        base.tab(name="ТМЦ")
        quantity = _columns(page, {"quantity": "Кол-во"})["quantity"]
        base.grid_cell(base.grid(case.product, lot), quantity, expect_value="2")
    check_stock(case, 0)
    case.workflow["writeoff_purchase"] = {"number": number, "invoice": case.reference, "lot": lot}
    case.checkpoint()
