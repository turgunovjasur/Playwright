"""Shaxslar guruhi / Ro'yxat"""
import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints.lists import person_group_list
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import selected_row


pytestmark = pytest.mark.api_external


def run_person_group_list(api, qa_person_group, qa_code):
    """1. Mijoz guruhi ID bo‘yicha topiladi."""
    with allure.step("1 · Mijoz guruhi ID bo‘yicha topiladi"):
        group_id, _ = qa_person_group
        row = selected_row(api, person_group_list, "person_group_id", group_id)
        require_fields(row, code=qa_code, name=qa_code, state="A")


case = method_case(
    run_person_group_list, "Shaxslar guruhi / Ro'yxat",
    "POS-01 · Mijoz guruhi ID bo‘yicha topiladi",
    "https://api.greenwhite.uz/#/api-v2-list/person-group-list",
)


@case
def test_32_person_group_list(api, qa_person_group, qa_code):
    run_person_group_list(api, qa_person_group, qa_code)
