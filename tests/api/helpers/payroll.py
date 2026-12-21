"""Synthetic staff and a dedicated, untaxed accrual type for the QA branch."""
from uuid import uuid4

from tests.api.core.client import positive_id, require_fields
from tests.api.core.public_client import check, now


def accrual_type(state, setup):
    code = "QAP" + state.code
    table = "anor/mpr/oper_type_list+accrual:table"
    cols = ["oper_type_id", "name", "code", "state"]
    filters = ["code", "=", code]
    if not setup.table(table, cols, filters=filters):
        item = setup.model("anor/mpr/oper_type+add_accrual")["data"]
        item.update(name=code, short_name=code, code=code, state="A", operation_kind="A",
                    accounting_type="E", income_tax_exists="N", pension_payment_exists="N",
                    social_payment_exists="N", corr_ref_type=[], corr_ref_id=[],
                    credit_ref_type=[], credit_ref_id=[])
        setup.call("anor/mpr/oper_type+add_accrual:save", item)
    saved = setup.one(table, cols, filters=filters)
    require_fields(saved, name=code, state="A")
    positive_id(saved["oper_type_id"])
    return code


def new_staff(state, setup, code):
    # Keep the identifier exclusive to our new synthetic employee.
    tin = "99" + str(uuid4().int % 10_000_000).zfill(7)
    table = "anor/mr/person/natural_person_list:table"
    filters = ["tin", "=", tin]
    check("Sinov raqami bo‘sh", setup.table(table, ["person_id"], filters=filters), [])
    saved = state.send(setup, "natural_client", first_name=code, code=code, tin=tin,
                       is_employee="Y", is_client="N")
    identity = positive_id(saved["person_id"])
    require_fields(setup.one(table, ["person_id", "code"], filters=filters), person_id=identity, code=code)
    row = setup.one("anor/mhr/employee_list:table", ["employee_id", "state"],
                    filters=["employee_id", "=", identity])
    require_fields(row, state="A")
    return tin


def book_data(number, operation, employee):
    date = now()
    return {"book_number": number, "book_date": date.strftime("%d.%m.%Y"), "book_name": number,
            "oper_type": operation, "month": date.strftime("01.%m.%Y"), "currency": "860",
            "items": [{"employee": employee, "amount": 1000}]}
