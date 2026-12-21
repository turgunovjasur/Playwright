"""Kassa operatsiyalari / Import"""
import allure
import pytest

from tests.api.core.endpoints.finance import cash_operation_import
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import check_incoming
from tests.api.helpers.finance import cash_journal


pytestmark = pytest.mark.api_external


def run_cash_operation_import_income(api, smartup, qa_code):
    """1. Kassa jurnalida kirim bir marta ko‘rinadi."""
    with allure.step("1 · Kassa jurnalida kirim bir marta ko‘rinadi"):
        journal = cash_journal(smartup, qa_code)
        check_incoming(api, cash_operation_import, journal, qa_code, 12000)


case = method_case(
    run_cash_operation_import_income, "Kassa operatsiyalari / Import",
    "POS-01 · Kassa jurnalida kirim bir marta ko‘rinadi",
    "https://api.greenwhite.uz/#/documents-finance/cash-operations-import",
)


@case
def test_22_cash_operation_import_income(api, smartup, qa_code):
    run_cash_operation_import_income(api, smartup, qa_code)
