"""Shaxslar guruhi / Eksport · https://api.greenwhite.uz/#/references/persons-group-export"""
import allure

from tests.api.methods.partners import person_group_export
from ..catalog import read_group, seed_person_group
from ..checks import marks


pytestmark = marks("Shaxslar guruhi / Eksport")


@allure.title("Shaxslar guruhi / Eksport · Mijoz guruhi kod bilan topiladi")
def test_person_group_export(api, api_state, qa_code):
    """1. Mijoz guruhi kod bilan topiladi."""
    with allure.step("1 · Mijoz guruhi kod bilan topiladi"):
        seed_person_group(api, api_state.user(), qa_code)
        read_group(api, person_group_export, "person", qa_code)
