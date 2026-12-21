"""Bank ko'chirmalari / Import"""
import allure
import pytest

from tests.api.core.endpoints.finance import bank_operation_import
from tests.api.core.reporting import method_case
from tests.api.helpers.bank import bank_journal
from tests.api.helpers.checks import check_incoming


pytestmark = pytest.mark.api_external


def run_bank_operation_import_income(api, smartup, qa_code):
    """1. Bank jurnalida kirim bir marta ko‘rinadi."""
    with allure.step("1 · Bank jurnalida kirim bir marta ko‘rinadi"):
        journal = bank_journal(smartup, qa_code)
        check_incoming(api, bank_operation_import, journal, qa_code, 12000)


case = method_case(
    run_bank_operation_import_income, "Bank ko'chirmalari / Import",
    "POS-01 · Bank jurnalida kirim bir marta ko‘rinadi",
    "https://api.greenwhite.uz/#/documents-finance/bank-statements-import",
)


@case
def test_19_bank_operation_import_income(api, smartup, qa_code):
    run_bank_operation_import_income(api, smartup, qa_code)
