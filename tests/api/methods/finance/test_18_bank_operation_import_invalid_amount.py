"""Bank ko'chirmalari / Import"""
import allure
import pytest

from tests.api.core.endpoints.finance import bank_operation_import
from tests.api.core.reporting import method_case
from tests.api.helpers.bank import bank_journal
from tests.api.helpers.checks import check_invalid_entry


pytestmark = pytest.mark.api_external


def run_bank_operation_import_invalid_amount(api, smartup, qa_code):
    """1. Yaroqsiz summa jurnalni o‘zgartirmaydi."""
    with allure.step("1 · Yaroqsiz summa jurnalni o‘zgartirmaydi"):
        journal = bank_journal(smartup, qa_code)
        check_invalid_entry(api, bank_operation_import, journal, qa_code, -1)


case = method_case(
    run_bank_operation_import_invalid_amount, "Bank ko'chirmalari / Import",
    "NEG-01 · Yaroqsiz summa jurnalni o‘zgartirmaydi",
    "https://api.greenwhite.uz/#/documents-finance/bank-statements-import",
)


@case
def test_18_bank_operation_import_invalid_amount(api, smartup, qa_code):
    run_bank_operation_import_invalid_amount(api, smartup, qa_code)
