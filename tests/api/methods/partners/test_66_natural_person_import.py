"""Jismoniy shaxslar / Import"""
import allure
import pytest

from tests.api.core.endpoints.partners import natural_person_import
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_natural_person_import(api, qa_code):
    """1. Jismoniy shaxs yangi kod bilan saqlanadi."""
    with allure.step("1 · Jismoniy shaxs yangi kod bilan saqlanadi"):
        item = {"code": qa_code, "first_name": qa_code, "last_name": "QA", "is_budgetarian": "N", "state": "A"}
        accepted(natural_person_import(api, {"natural_person": [item]}), code=qa_code)


case = method_case(
    run_natural_person_import, "Jismoniy shaxslar / Import",
    "POS-01 · Jismoniy shaxs yangi kod bilan saqlanadi",
    "https://api.greenwhite.uz/#/references/natural-persons-import",
)


@case
def test_66_natural_person_import(api, qa_code):
    run_natural_person_import(api, qa_code)
