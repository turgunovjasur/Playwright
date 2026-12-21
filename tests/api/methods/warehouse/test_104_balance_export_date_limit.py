"""TMQ qoldig'i / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import balance_export
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import check_date_limit


pytestmark = pytest.mark.api_external


def run_balance_export_date_limit(api, api_state):
    """1. 31 kundan uzun oraliq rad etiladi."""
    with allure.step("1 · 31 kundan uzun oraliq rad etiladi"):
        check_date_limit(api, balance_export, api_state["filial_legal_person_code"])


case = method_case(
    run_balance_export_date_limit, "TMQ qoldig'i / Eksport",
    "NEG-01 · 31 kundan uzun oraliq rad etiladi",
    "https://api.greenwhite.uz/#/balance/inventory-balance-export",
)


@case
def test_104_balance_export_date_limit(api, api_state):
    run_balance_export_date_limit(api, api_state)
