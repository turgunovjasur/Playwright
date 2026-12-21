"""Qaytarish / Eksport"""
import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints import orders
from tests.api.core.endpoints.orders import return_export
from tests.api.core.public_client import import_one, one
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_return_export(api, qa_return):
    """1. Qaytarim asl sotuvga bog‘liq."""
    with allure.step("1 · Qaytarim asl sotuvga bog‘liq"):
        import_one(api, orders.return_import, "return", qa_return)
        number = qa_return["external_id"]
        row = one(return_export(api, {"external_id": number}), "return", external_id=number, status="D")
        require_fields(row, order_deal_id=qa_return["order_deal_id"])


case = method_case(
    run_return_export, "Qaytarish / Eksport",
    "POS-01 · Qaytarim asl sotuvga bog‘liq",
    "https://api.greenwhite.uz/#/documents-sale/return-export",
)


@case
def test_57_return_export(api, qa_return):
    run_return_export(api, qa_return)
