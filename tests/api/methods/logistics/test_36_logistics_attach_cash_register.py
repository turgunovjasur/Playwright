"""Logistika: kassani biriktirish"""
import allure
import pytest

from tests.api.core.endpoints.logistics import logistics_attach_cash_register
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_logistics_attach_cash_register(api, qa_code):
    """1. Mavjud bo‘lmagan transport ID si rad etiladi."""
    with allure.step("1 · Mavjud bo‘lmagan transport ID si rad etiladi"):
        item = {"van_id": -1, "cash_register_id": qa_code, "cash_register_kind": "A"}
        api.expect_rejection(logistics_attach_cash_register, {"data": [item]},
                             reason=r"van|транспорт|машин|no_data_found|не найден|not found", reference="-1")


case = method_case(
    run_logistics_attach_cash_register, "Logistika: kassani biriktirish",
    "NEG-01 · Mavjud bo‘lmagan transport ID si rad etiladi",
    "https://api.greenwhite.uz/#/documents-logistics/logistics-attach-cash-register",
)


@case
def test_36_logistics_attach_cash_register(api, qa_code):
    run_logistics_attach_cash_register(api, qa_code)
