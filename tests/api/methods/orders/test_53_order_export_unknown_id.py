"""Buyurtma / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.orders import order_export
from tests.api.core.public_client import check, records
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_order_export_unknown_id(api, qa_code):
    """1. Noma’lum tashqi ID bo‘yicha bo‘sh ro‘yxat."""
    with allure.step("1 · Noma’lum tashqi ID bo‘yicha bo‘sh ro‘yxat"):
        check("Buyurtmalar", records(order_export(api, {"external_id": qa_code}), "order"), [])


case = method_case(
    run_order_export_unknown_id, "Buyurtma / Eksport",
    "NEG-01 · Noma’lum tashqi ID bo‘yicha bo‘sh ro‘yxat",
    "https://api.greenwhite.uz/#/documents-sale/order-export",
)


@case
def test_53_order_export_unknown_id(api, qa_code):
    run_order_export_unknown_id(api, qa_code)
