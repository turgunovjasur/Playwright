"""Ish haqi vedomosti / Import"""
import allure
import pytest

from tests.api.core.endpoints.accounting import payroll_book_import
from tests.api.core.reporting import method_case
from tests.api.helpers.payroll import accrual_type, book_data


pytestmark = pytest.mark.api_external


def run_payroll_book_import(api, smartup, qa_code):
    """1. Noma’lum xodim hisobiga ish haqi yozilmaydi."""
    with allure.step("1 · Noma’lum xodim hisobiga ish haqi yozilmaydi"):
        state, _, setup = smartup
        item = book_data(qa_code, accrual_type(state, setup), qa_code)
        api.expect_rejection(payroll_book_import, {"book": [item]},
                             reason=r"employee|сотрудник|работник|person|лицо|табельн|физ.*лиц")


case = method_case(
    run_payroll_book_import, "Ish haqi vedomosti / Import",
    "NEG-01 · Noma’lum xodim hisobiga ish haqi yozilmaydi",
    "https://api.greenwhite.uz/#/documents-payroll/payroll-book-import",
)


@case
def test_03_payroll_book_import(api, smartup, qa_code):
    run_payroll_book_import(api, smartup, qa_code)
