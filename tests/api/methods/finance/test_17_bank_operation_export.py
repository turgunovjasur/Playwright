"""Bank ko'chirmalari / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.finance import bank_operation_export
from tests.api.core.reporting import method_case
from tests.api.helpers.bank import bank_journal
from tests.api.helpers.checks import check_journal_entry


pytestmark = pytest.mark.api_external


def run_bank_operation_export(api, smartup, qa_code):
    """1. Operatsiyaning ID si va summasi mos."""
    with allure.step("1 · Operatsiyaning ID si va summasi mos"):
        journal = bank_journal(smartup, qa_code)
        check_journal_entry(api, bank_operation_export, journal, qa_code, 12000)


case = method_case(
    run_bank_operation_export, "Bank ko'chirmalari / Eksport",
    "POS-01 · Operatsiyaning ID si va summasi mos",
    "https://api.greenwhite.uz/#/documents-finance/bank-statements-export",
)


@case
def test_17_bank_operation_export(api, smartup, qa_code):
    run_bank_operation_export(api, smartup, qa_code)
