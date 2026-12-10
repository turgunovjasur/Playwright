"""SCN-030. Two independent purchases of ten units at 5 000 UZS."""
import allure
from playwright.sync_api import expect

from tests.regression.helpers.retry.checkpoints import reuse, value, verified
from tests.regression.test_orders.helpers.flows.settlement import _columns
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.regression.test_purchases.flows.receipts import WAREHOUSE, open_receipt, post_purchase, post_receipt, check_stock
from tests.regression.test_purchases.flows.reports import check_material_report, check_purchase_report, check_receipt_report
from tests.shared.list_search import search_list_by_field


def check_exhausted(case, purchase):
    with allure.step("To‘liq qabul qilingan xaridni yangi kirim uchun qidirish"):
        open_receipt(case)
        base = OrderPage(case.page)
        base.b_input(placeholder="Поиск закупки", action="expect_empty", search_text=purchase)
        base.b_input(placeholder="Поиск закупки", action="close")


def check_automatic_document(case, supplier, amount, *, read_number=False):
    with allure.step(f"Yetkazib beruvchining yagona avtomatik kirimi {amount} so‘m"):
        base = OrderPage(case.page)
        base.navigate_to(tab="Склад", name="Поступления ТМЦ на склад")
        base.expect_page(heading="Поступления ТМЦ на склад", url="input_list")
        fields = {"supplier": "Поставщик", "total": "Сумма"}
        if read_number:
            fields["number"] = "Номер"
        columns = _columns(case.page, fields)
        response = search_list_by_field(base, "input_list", "supplier_names", supplier, setting_label="Поставщик")
        case.check("Yetkazib beruvchining kirim hujjatlari soni", 1, int(response.json()["count"]))
        row = base.grid(supplier, WAREHOUSE, "Завершено")
        expect(base.grid_cell(row, columns["supplier"])).to_have_text(supplier)
        total = base.grid_cell(row, columns["total"], return_value=True, remove_spaces=True)
        case.check("Avtomatik kirim summasi", str(amount), total)
        if read_number:
            return base.grid_cell(row, columns["number"], return_value=True).strip()


def automatic_receipt(case):
    """1. Nol qoldiq. 2. Ombor bilan xarid. 3. Bitta kirim va aynan 10 dona."""
    supplier = case.workflow["purchase_supplier"]
    if not reuse("opening"):
        check_stock(case, 0)
        verified("opening")
    purchase = value("purchase_number")
    if not purchase:
        purchase = post_purchase(case, supplier, "A" + case.reference, with_receipt=True)
        value("purchase_number", purchase)
    receipt = check_automatic_document(case, supplier, 50000, read_number=True)
    check_exhausted(case, purchase)
    check_stock(case, 10)
    ids = check_receipt_report(case, purchase, [(receipt, 10, 50000)])
    check_purchase_report(case, ids["purchase_id"], 10, 50000)
    check_material_report(case, 10)


def partial_receipts(case):
    """1. Alohida xarid. 2. 6 dona. 3. Qolgan 4 dona. 4. Keyingi kirim uchun qoldiq yo‘q."""
    supplier = case.workflow["purchase_supplier"]
    lot = "P" + case.reference
    if not reuse("opening"):
        check_stock(case, 0)
        verified("opening")
    purchase = value("purchase_number")
    if not purchase:
        purchase = post_purchase(case, supplier, lot)
        value("purchase_number", purchase)
    if not reuse("unreceived"):
        check_stock(case, 0)
        verified("unreceived")
    for quantity, remaining in ((6, 10), (4, 4)):
        receipt = f"{case.reference}-{quantity}"
        if not reuse(receipt + "_posted"):
            post_receipt(case, supplier, purchase, lot, receipt, quantity=quantity, remaining=remaining)
            verified(receipt + "_posted")
        if not reuse(receipt + "_checked"):
            check_stock(case, 10 - remaining + quantity)
            verified(receipt + "_checked")
    check_exhausted(case, purchase)
    check_stock(case, 10)
    check_receipt_report(case, purchase, [(f"{case.reference}-6", 6, 30000),
                                          (f"{case.reference}-4", 4, 20000)])
    check_material_report(case, 10)
