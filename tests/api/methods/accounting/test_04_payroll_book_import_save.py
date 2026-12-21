"""Ish haqi vedomosti / Import"""
import allure
import pytest

from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints.accounting import payroll_book_import
from tests.api.core.public_client import accepted, check
from tests.api.core.reporting import method_case
from tests.api.helpers.payroll import accrual_type, book_data, new_staff


pytestmark = pytest.mark.api_external


def run_payroll_book_import_save(api, smartup, qa_code):
    """1. Alohida QA xodimiga bitta ish haqi hujjati yoziladi."""
    with allure.step("1 · Alohida QA xodimiga bitta ish haqi hujjati yoziladi"):
        state, _, setup = smartup
        operation = accrual_type(state, setup)
        employee = new_staff(state, setup, qa_code)
        item = book_data(qa_code, operation, employee)
        table = "anor/mpr/book_list:table"
        fields = ["book_id", "book_number"]
        filters = ["book_number", "=", qa_code]
        check("Hujjat raqami yangi", setup.table(table, fields, filters=filters), [])
        accepted(payroll_book_import(api, {"book": [item]}))
        saved = setup.one(table, fields, filters=filters)
        positive_id(saved["book_id"])
        require_fields(saved, book_number=qa_code)


case = method_case(
    run_payroll_book_import_save, "Ish haqi vedomosti / Import",
    "POS-01 · Alohida QA xodimiga bitta ish haqi hujjati yoziladi",
    "https://api.greenwhite.uz/#/documents-payroll/payroll-book-import",
)


@case
def test_04_payroll_book_import_save(api, smartup, qa_code):
    run_payroll_book_import_save(api, smartup, qa_code)
