"""Kirim / Import"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import input_import
from tests.api.core.public_client import check
from tests.api.core.reporting import method_case
from tests.api.helpers.inventory import stock
from tests.api.helpers.receipts import receipt_data


pytestmark = pytest.mark.api_external


def run_input_import_invalid_status(api, qa_purchase):
    """1. X statusi omborni o‘zgartirmaydi."""
    with allure.step("1 · X statusi omborni o‘zgartirmaydi"):
        prepared, source = qa_purchase
        ref, _, goods, warehouse = prepared
        item = receipt_data(warehouse, source, ref + "R", 6, status="X")
        api.expect_rejection(input_import, {"input": [item]}, reference=item["external_id"], reason=r"error input status")
        check("Ombor", stock(api, warehouse, goods), (0, 0))


case = method_case(
    run_input_import_invalid_status, "Kirim / Import",
    "NEG-01 · X statusi omborni o‘zgartirmaydi",
    "https://api.greenwhite.uz/#/documents-warehouse/receipts-to-warehouse-import",
)


@case
def test_114_input_import_invalid_status(api, qa_purchase):
    run_input_import_invalid_status(api, qa_purchase)
