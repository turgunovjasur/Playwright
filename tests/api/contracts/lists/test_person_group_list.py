"""Shaxslar guruhi / Ro'yxat · https://api.greenwhite.uz/#/api-v2-list/person-group-list"""
import allure

from tests.api.core.client import require_fields
from tests.api.methods.lists import person_group_list
from ..checks import marks, selected_row


pytestmark = marks("Shaxslar guruhi / Ro'yxat")


@allure.title("Shaxslar guruhi / Ro'yxat · Mijoz guruhi ID bo‘yicha topiladi")
def test_person_group_list(api, qa_person_group, qa_code):
    """1. Mijoz guruhi ID bo‘yicha topiladi."""
    with allure.step("1 · Mijoz guruhi ID bo‘yicha topiladi"):
        group_id, _ = qa_person_group
        row = selected_row(api, person_group_list, "person_group_id", group_id)
        require_fields(row, code=qa_code, name=qa_code, state="A")
