"""Jismoniy shaxslar / Import · https://api.greenwhite.uz/#/references/natural-persons-import"""
import allure

from tests.api.core.public_client import accepted
from tests.api.methods.partners import natural_person_import
from ..checks import marks


pytestmark = marks("Jismoniy shaxslar / Import")


@allure.title("Jismoniy shaxslar / Import · Jismoniy shaxs yangi kod bilan saqlanadi")
def test_natural_person_import(api, qa_code):
    """1. Jismoniy shaxs yangi kod bilan saqlanadi."""
    with allure.step("1 · Jismoniy shaxs yangi kod bilan saqlanadi"):
        item = {"code": qa_code, "first_name": qa_code, "last_name": "QA", "is_budgetarian": "N", "state": "A"}
        accepted(natural_person_import(api, {"natural_person": [item]}), code=qa_code)
