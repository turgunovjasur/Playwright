"""Kirim / Import"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import input_import
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.inventory import check_stock_after_import
from tests.api.helpers.receipts import receipt_data


pytestmark = pytest.mark.api_external


def run_input_import_partial(api, qa_purchase):
    """1. Xaridning 6 donasini kirim qilish."""
    with allure.step("1 · Xaridning 6 donasini kirim qilish"):
        prepared, source = qa_purchase
        ref, _, goods, warehouse = prepared
        item = receipt_data(warehouse, source, ref + "R", 6)
        accepted(input_import(api, {"input": [item]}))
        check_stock_after_import("Ombor", api, warehouse, goods, (6, 6))


case = method_case(
    run_input_import_partial, "Kirim / Import",
    "POS-01 · Xaridning 6 donasini kirim qilish",
    "https://api.greenwhite.uz/#/documents-warehouse/receipts-to-warehouse-import",
)


@case
def test_113_input_import_partial(api, qa_purchase):
    run_input_import_partial(api, qa_purchase)
