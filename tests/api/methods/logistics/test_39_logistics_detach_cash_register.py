"""Logistika: kassani ajratish"""
import allure
import pytest

from tests.api.core.endpoints.logistics import logistics_detach_cash_register
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_logistics_detach_cash_register(api):
    """1. Mavjud bo‘lmagan transport ID si rad etiladi."""
    with allure.step("1 · Mavjud bo‘lmagan transport ID si rad etiladi"):
        item = {"van_id": -1}
        api.expect_rejection(logistics_detach_cash_register, {"vans": [item]},
                             reason=r"van|транспорт|машин|no_data_found|не найден|not found", reference="-1")


case = method_case(
    run_logistics_detach_cash_register, "Logistika: kassani ajratish",
    "NEG-01 · Mavjud bo‘lmagan transport ID si rad etiladi",
    "https://api.greenwhite.uz/#/documents-logistics/logistics-detach-cash-register",
)


@case
def test_39_logistics_detach_cash_register(api):
    run_logistics_detach_cash_register(api)
