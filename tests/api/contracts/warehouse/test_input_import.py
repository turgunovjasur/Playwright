"""Kirim / Import · https://api.greenwhite.uz/#/documents-warehouse/receipts-to-warehouse-import"""
import allure

from tests.api.core.public_client import accepted, check
from tests.api.business.inventory import check_stock_after_import, stock
from tests.api.methods.warehouse import input_import
from tests.api.business.receipts import receipt_data
from ..checks import marks


pytestmark = marks("Kirim / Import")


@allure.title("Kirim / Import · Xaridning 6 donasini kirim qilish")
def test_input_import_partial(api, qa_purchase):
    """1. Xaridning 6 donasini kirim qilish."""
    with allure.step("1 · Xaridning 6 donasini kirim qilish"):
        prepared, source = qa_purchase
        ref, _, goods, warehouse = prepared
        item = receipt_data(warehouse, source, ref + "R", 6)
        accepted(input_import(api, {"input": [item]}))
        check_stock_after_import("Ombor", api, warehouse, goods, (6, 6))


@allure.title("Kirim / Import · X statusi omborni o‘zgartirmaydi")
def test_input_import_invalid_status(api, qa_purchase):
    """1. X statusi omborni o‘zgartirmaydi."""
    with allure.step("1 · X statusi omborni o‘zgartirmaydi"):
        prepared, source = qa_purchase
        ref, _, goods, warehouse = prepared
        item = receipt_data(warehouse, source, ref + "R", 6, status="X")
        api.expect_rejection(input_import, {"input": [item]}, reference=item["external_id"], reason=r"error input status")
        check("Ombor", stock(api, warehouse, goods), (0, 0))
