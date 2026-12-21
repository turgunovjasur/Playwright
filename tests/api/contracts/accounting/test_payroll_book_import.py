"""Ish haqi vedomosti / Import · https://api.greenwhite.uz/#/documents-payroll/payroll-book-import"""
import allure

from tests.api.core.client import positive_id, require_fields
from tests.api.core.public_client import accepted, check
from tests.api.methods.accounting import payroll_book_import
from ..checks import marks
from ..payroll import accrual_type, book_data, new_staff


pytestmark = marks("Ish haqi vedomosti / Import")


@allure.title("Ish haqi vedomosti / Import · Noma’lum xodim hisobiga ish haqi yozilmaydi")
def test_payroll_book_import(api, smartup, qa_code):
    """1. Noma’lum xodim hisobiga ish haqi yozilmaydi."""
    with allure.step("1 · Noma’lum xodim hisobiga ish haqi yozilmaydi"):
        state, _, setup = smartup
        item = book_data(qa_code, accrual_type(state, setup), qa_code)
        api.expect_rejection(payroll_book_import, {"book": [item]},
                             reason=r"employee|сотрудник|работник|person|лицо|табельн|физ.*лиц")


@allure.title("Ish haqi vedomosti / Import · Alohida QA xodimiga bitta ish haqi hujjati yoziladi")
def test_payroll_book_import_save(api, smartup, qa_code):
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
