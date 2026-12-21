"""Kassa operatsiyalari / Import"""
import allure
import pytest

from tests.api.core.endpoints.finance import cash_operation_import
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import check_invalid_entry
from tests.api.helpers.finance import cash_journal


pytestmark = pytest.mark.api_external


def run_cash_operation_import_invalid_amount(api, smartup, qa_code):
    """1. Yaroqsiz summa jurnalni o‘zgartirmaydi."""
    with allure.step("1 · Yaroqsiz summa jurnalni o‘zgartirmaydi"):
        journal = cash_journal(smartup, qa_code)
        check_invalid_entry(api, cash_operation_import, journal, qa_code, 0)


case = method_case(
    run_cash_operation_import_invalid_amount, "Kassa operatsiyalari / Import",
    "NEG-01 · Yaroqsiz summa jurnalni o‘zgartirmaydi",
    "https://api.greenwhite.uz/#/documents-finance/cash-operations-import",
)


@case
def test_21_cash_operation_import_invalid_amount(api, smartup, qa_code):
    run_cash_operation_import_invalid_amount(api, smartup, qa_code)
