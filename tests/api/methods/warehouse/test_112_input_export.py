"""Kirim / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import input_export
from tests.api.core.public_client import one
from tests.api.core.reporting import method_case
from tests.api.helpers.receipts import receive, verify_receipt


pytestmark = pytest.mark.api_external


def run_input_export(api, qa_purchase):
    """1. Kirim bilan xarid qatorini bog‘lash."""
    with allure.step("1 · Kirim bilan xarid qatorini bog‘lash"):
        prepared, source = qa_purchase
        ref, _, goods, warehouse = prepared
        number = ref + "R"
        identity = receive(api, warehouse, goods, source, number, 4)
        doc = one(input_export(api, {"external_id": number}), "input", input_id=identity)
        verify_receipt(doc, warehouse, goods, source, 4)


case = method_case(
    run_input_export, "Kirim / Eksport",
    "POS-01 · Kirim bilan xarid qatorini bog‘lash",
    "https://api.greenwhite.uz/#/documents-warehouse/receipts-to-warehouse-export",
)


@case
def test_112_input_export(api, qa_purchase):
    run_input_export(api, qa_purchase)
