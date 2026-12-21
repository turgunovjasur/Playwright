"""Shaxs turi / Ro'yxat"""
import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints.lists import person_type_list
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import selected_row


pytestmark = pytest.mark.api_external


def run_person_type_list(api, qa_person_group, qa_code):
    """1. Mijoz turi o‘z guruhiga bog‘langan."""
    with allure.step("1 · Mijoz turi o‘z guruhiga bog‘langan"):
        group_id, type_id = qa_person_group
        # V2 hujjatida person_group_ids filtri person_type_id bilan solishtiriladi.
        row = selected_row(api, person_type_list, "person_group_id", type_id, result_key="person_type_id")
        require_fields(row, person_group_id=group_id, code=qa_code + "T", state="A")


case = method_case(
    run_person_type_list, "Shaxs turi / Ro'yxat",
    "POS-01 · Mijoz turi o‘z guruhiga bog‘langan",
    "https://api.greenwhite.uz/#/api-v2-list/person-type-list",
)


@case
def test_33_person_type_list(api, qa_person_group, qa_code):
    run_person_type_list(api, qa_person_group, qa_code)
