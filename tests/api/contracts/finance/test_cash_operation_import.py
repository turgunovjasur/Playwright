"""Kassa operatsiyalari / Import · https://api.greenwhite.uz/#/documents-finance/cash-operations-import"""
import allure

from tests.api.business.finance import cash_journal
from tests.api.methods.finance import cash_operation_import
from ..checks import check_incoming, check_invalid_entry, marks


pytestmark = marks("Kassa operatsiyalari / Import")


@allure.title("Kassa operatsiyalari / Import · Yaroqsiz summa jurnalni o‘zgartirmaydi")
def test_cash_operation_import_invalid_amount(api, smartup, qa_code):
    """1. Yaroqsiz summa jurnalni o‘zgartirmaydi."""
    with allure.step("1 · Yaroqsiz summa jurnalni o‘zgartirmaydi"):
        journal = cash_journal(smartup, qa_code)
        check_invalid_entry(api, cash_operation_import, journal, qa_code, 0)


@allure.title("Kassa operatsiyalari / Import · Kassa jurnalida kirim bir marta ko‘rinadi")
def test_cash_operation_import_income(api, smartup, qa_code):
    """1. Kassa jurnalida kirim bir marta ko‘rinadi."""
    with allure.step("1 · Kassa jurnalida kirim bir marta ko‘rinadi"):
        journal = cash_journal(smartup, qa_code)
        check_incoming(api, cash_operation_import, journal, qa_code, 12000)
