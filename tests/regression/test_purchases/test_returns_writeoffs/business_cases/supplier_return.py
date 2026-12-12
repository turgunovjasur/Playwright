"""SCN-031. Return received goods to the supplier from the original lot."""
import re

from tests.regression.helpers.retry.checkpoints import reuse, value, verified
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.regression.test_purchases.flows.receipts import guard_submit, post_purchase, select_warehouse, lookup_prefill, check_stock
from tests.regression.test_purchases.flows.supplier_accounts import check_accounts
from tests.shared.warehouse_reports import check_movement_totals
from tests.shared.navigation import open_form_from_list
from tests.shared.list_search import find_list_record
from tests.shared.settlement_reports import check_supplier_reconciliation
from tests.regression.test_purchases.flows.reports import supplier_purchase_id


def supplier_return(case):
    supplier = case.workflow["purchase_supplier"]
    lot, reference = "L" + case.reference, "R" + case.reference
    purchase = post_purchase(case, supplier, lot, with_receipt=True)
    purchase_id = supplier_purchase_id(case, supplier, purchase)
    if not reuse("received_and_due"):
        check_stock(case, 10)
        check_accounts(case, supplier, debt=50000, advance=0)
        verified("received_and_due")
    if not reuse("return_posted"):
        base = OrderPage(case.page)
        base.navigate_to(tab="Склад", name="Возвраты поставщику")
        base.expect_page(heading="Возвраты поставщику", url="return_list")
        with lookup_prefill(case.page, "return+add:warehouses") as candidates:
            open_form_from_list(case.page, heading="Возврат поставщику (создание)", url=re.compile(r"return(?:%2[bB]|\+)add"))
        base.b_input(placeholder="Поиск закупки", search_text=purchase, exact=False,
                     lookup_route="return+add:purchases", stop_after_select=True)
        base.input(label="Номер закупки", expect_value=purchase)
        base.input(label="Поставщик", expect_value=supplier)
        base.input(label="Номер", value=reference)
        select_warehouse(base, candidates)
        base.checkbox(label="Заполнить возврат по оприходованным на склад ТМЦ", checked=True)
        base.checkbox(label="Заполнить возврат по неоприходованным на склад ТМЦ", checked=False)
        base.click(name="Далее", exact=True)
        base.b_input(placeholder="Поиск", search_text=case.product, exact=False,
                     option_contains=(lot,), lookup_route=":fast_search_query", stop_after_select=True)
        row = base.grid(lot, "10")
        base.input(locator=row.locator("[data-smt-col-key=quantity] input"), value="2", press_tab=True)
        base.click(name="Далее", exact=True)
        base.text("Общее кол-во", "Завершить")
        base.input(label="ИТОГО", expect_value="10000")
        base.grid(case.product, lot, "2", "10 000")
        guard_submit("supplier_return", reference)
        base.click(name="Завершить", exact=True)
        base.confirm_biruni("Завершить?")
        base.expect_page(heading="Возвраты поставщику", url="return_list")
        record = find_list_record(base, "return_list", "return_number", reference, setting_label="Номер")
        return_id = record["return_id"]
        value("supplier_return_id", return_id)
        base.grid(reference, supplier, "Завершен")
        verified("return_posted")
    else:
        return_id = value("supplier_return_id")
    check_supplier_reconciliation(case, supplier, purchase_id, {f"Возвраты поставщику: {return_id}": 10000})
    check_stock(case, 8)
    check_accounts(case, supplier, debt=50000, advance=10000)
    check_movement_totals(case, {"Поступления ТМЦ на склад": 10, "Возврат поставщику": 2, "Остаток на конец": 8})
