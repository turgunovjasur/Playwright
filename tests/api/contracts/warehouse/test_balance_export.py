"""TMQ qoldig'i / Eksport · https://api.greenwhite.uz/#/balance/inventory-balance-export"""
import allure

from tests.api.core.public_client import check
from tests.api.methods.warehouse import balance_export
from ..checks import check_date_limit, marks, stock_on_day


pytestmark = marks("TMQ qoldig'i / Eksport")


@allure.title("TMQ qoldig'i / Eksport · O‘nta mahsulotdan to‘rttasi sotilgach oltita qoladi")
def test_balance_export_stock(api, api_state, qa_order):
    """1. O‘nta mahsulotdan to‘rttasi sotilgach oltita qoladi."""
    with allure.step("1 · O‘nta mahsulotdan to‘rttasi sotilgach oltita qoladi"):
        balance = stock_on_day(api, balance_export, api_state["filial_legal_person_code"], qa_order[0])
        check("Qoldiq", balance, 6)


@allure.title("TMQ qoldig'i / Eksport · 31 kundan uzun oraliq rad etiladi")
def test_balance_export_date_limit(api, api_state):
    """1. 31 kundan uzun oraliq rad etiladi."""
    with allure.step("1 · 31 kundan uzun oraliq rad etiladi"):
        check_date_limit(api, balance_export, api_state["filial_legal_person_code"])
