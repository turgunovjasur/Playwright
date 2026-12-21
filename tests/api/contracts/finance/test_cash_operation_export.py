"""Kassa operatsiyalari / Eksport · https://api.greenwhite.uz/#/documents-finance/cash-operations-export"""
import allure

from tests.api.business.finance import cash_journal
from tests.api.methods.finance import cash_operation_export
from ..checks import check_journal_entry, marks


pytestmark = marks("Kassa operatsiyalari / Eksport")


@allure.title("Kassa operatsiyalari / Eksport · Operatsiyaning ID si va summasi mos")
def test_cash_operation_export(api, smartup, qa_code):
    """1. Operatsiyaning ID si va summasi mos."""
    with allure.step("1 · Operatsiyaning ID si va summasi mos"):
        journal = cash_journal(smartup, qa_code)
        check_journal_entry(api, cash_operation_export, journal, qa_code, 12000)
