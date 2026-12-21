"""Bank ko'chirmalari / Eksport · https://api.greenwhite.uz/#/documents-finance/bank-statements-export"""
import allure

from tests.api.business.bank import bank_journal
from tests.api.methods.finance import bank_operation_export
from ..checks import check_journal_entry, marks


pytestmark = marks("Bank ko'chirmalari / Eksport")


@allure.title("Bank ko'chirmalari / Eksport · Operatsiyaning ID si va summasi mos")
def test_bank_operation_export(api, smartup, qa_code):
    """1. Operatsiyaning ID si va summasi mos."""
    with allure.step("1 · Operatsiyaning ID si va summasi mos"):
        journal = bank_journal(smartup, qa_code)
        check_journal_entry(api, bank_operation_export, journal, qa_code, 12000)
