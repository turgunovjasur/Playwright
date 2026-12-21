"""Yuridik shaxs / Import"""
import allure
import pytest

from tests.api.core.endpoints.partners import legal_person_import
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_legal_person_import(api, qa_code):
    """1. Yuridik shaxs yangi kod bilan saqlanadi."""
    with allure.step("1 · Yuridik shaxs yangi kod bilan saqlanadi"):
        item = {"code": qa_code, "name": qa_code, "short_name": qa_code, "is_budgetarian": "N", "state": "A"}
        accepted(legal_person_import(api, {"legal_person": [item]}), code=qa_code)


case = method_case(
    run_legal_person_import, "Yuridik shaxs / Import",
    "POS-01 · Yuridik shaxs yangi kod bilan saqlanadi",
    "https://api.greenwhite.uz/#/references/legal-entity-import",
)


@case
def test_64_legal_person_import(api, qa_code):
    run_legal_person_import(api, qa_code)
