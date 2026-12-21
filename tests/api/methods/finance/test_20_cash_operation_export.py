"""Kassa operatsiyalari / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.finance import cash_operation_export
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import check_journal_entry
from tests.api.helpers.finance import cash_journal


pytestmark = pytest.mark.api_external


def run_cash_operation_export(api, smartup, qa_code):
    """1. Operatsiyaning ID si va summasi mos."""
    with allure.step("1 · Operatsiyaning ID si va summasi mos"):
        journal = cash_journal(smartup, qa_code)
        check_journal_entry(api, cash_operation_export, journal, qa_code, 12000)


case = method_case(
    run_cash_operation_export, "Kassa operatsiyalari / Eksport",
    "POS-01 · Operatsiyaning ID si va summasi mos",
    "https://api.greenwhite.uz/#/documents-finance/cash-operations-export",
)


@case
def test_20_cash_operation_export(api, smartup, qa_code):
    run_cash_operation_export(api, smartup, qa_code)
