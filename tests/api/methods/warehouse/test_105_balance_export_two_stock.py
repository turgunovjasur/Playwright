"""TMQ qoldig'i / Valyuta bo'yicha eksport"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import balance_export_two
from tests.api.core.public_client import check
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import stock_on_day


pytestmark = pytest.mark.api_external


def run_balance_export_two_stock(api, api_state, qa_order):
    """1. O‘nta mahsulotdan to‘rttasi sotilgach oltita qoladi."""
    with allure.step("1 · O‘nta mahsulotdan to‘rttasi sotilgach oltita qoladi"):
        balance = stock_on_day(api, balance_export_two, api_state["filial_legal_person_code"], qa_order[0])
        check("Qoldiq", balance, 6)


case = method_case(
    run_balance_export_two_stock, "TMQ qoldig'i / Valyuta bo'yicha eksport",
    "POS-01 · O‘nta mahsulotdan to‘rttasi sotilgach oltita qoladi",
    "https://api.greenwhite.uz/#/balance/inventory-balance-export-by-currency",
)


@case
def test_105_balance_export_two_stock(api, api_state, qa_order):
    run_balance_export_two_stock(api, api_state, qa_order)
