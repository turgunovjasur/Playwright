"""Bank ko'chirmalari / Import · https://api.greenwhite.uz/#/documents-finance/bank-statements-import"""
import allure

from tests.api.business.bank import bank_journal
from tests.api.methods.finance import bank_operation_import
from ..checks import check_incoming, check_invalid_entry, marks


pytestmark = marks("Bank ko'chirmalari / Import")


@allure.title("Bank ko'chirmalari / Import · Yaroqsiz summa jurnalni o‘zgartirmaydi")
def test_bank_operation_import_invalid_amount(api, smartup, qa_code):
    """1. Yaroqsiz summa jurnalni o‘zgartirmaydi."""
    with allure.step("1 · Yaroqsiz summa jurnalni o‘zgartirmaydi"):
        journal = bank_journal(smartup, qa_code)
        check_invalid_entry(api, bank_operation_import, journal, qa_code, -1)


@allure.title("Bank ko'chirmalari / Import · Bank jurnalida kirim bir marta ko‘rinadi")
def test_bank_operation_import_income(api, smartup, qa_code):
    """1. Bank jurnalida kirim bir marta ko‘rinadi."""
    with allure.step("1 · Bank jurnalida kirim bir marta ko‘rinadi"):
        journal = bank_journal(smartup, qa_code)
        check_incoming(api, bank_operation_import, journal, qa_code, 12000)
