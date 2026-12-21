"""Shaxs turi / Ro'yxat · https://api.greenwhite.uz/#/api-v2-list/person-type-list"""
import allure

from tests.api.core.client import require_fields
from tests.api.methods.lists import person_type_list
from ..checks import marks, selected_row


pytestmark = marks("Shaxs turi / Ro'yxat")


@allure.title("Shaxs turi / Ro'yxat · Mijoz turi o‘z guruhiga bog‘langan")
def test_person_type_list(api, qa_person_group, qa_code):
    """1. Mijoz turi o‘z guruhiga bog‘langan."""
    with allure.step("1 · Mijoz turi o‘z guruhiga bog‘langan"):
        group_id, type_id = qa_person_group
        # V2 hujjatida person_group_ids filtri person_type_id bilan solishtiriladi.
        row = selected_row(api, person_type_list, "person_group_id", type_id, result_key="person_type_id")
        require_fields(row, person_group_id=group_id, code=qa_code + "T", state="A")
