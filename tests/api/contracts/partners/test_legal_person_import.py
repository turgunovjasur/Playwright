"""Yuridik shaxs / Import · https://api.greenwhite.uz/#/references/legal-entity-import"""
import allure

from tests.api.core.public_client import accepted
from tests.api.methods.partners import legal_person_import
from ..checks import marks


pytestmark = marks("Yuridik shaxs / Import")


@allure.title("Yuridik shaxs / Import · Yuridik shaxs yangi kod bilan saqlanadi")
def test_legal_person_import(api, qa_code):
    """1. Yuridik shaxs yangi kod bilan saqlanadi."""
    with allure.step("1 · Yuridik shaxs yangi kod bilan saqlanadi"):
        item = {"code": qa_code, "name": qa_code, "short_name": qa_code, "is_budgetarian": "N", "state": "A"}
        accepted(legal_person_import(api, {"legal_person": [item]}), code=qa_code)
