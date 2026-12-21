"""Jismoniy shaxs / Ro'yxat · https://api.greenwhite.uz/#/api-v2-list/natural-person-list"""
import allure

from tests.api.core.client import require_fields
from tests.api.core.public_client import check
from tests.api.methods.lists import natural_person_list
from ..checks import marks, selected_row


pytestmark = marks("Jismoniy shaxs / Ro'yxat")


@allure.title("Jismoniy shaxs / Ro'yxat · Jismoniy shaxs ID bo‘yicha yagona faol qator qaytadi")
def test_natural_person_list(api, api_state):
    """1. Jismoniy shaxs ID bo‘yicha yagona faol qator qaytadi."""
    with allure.step("1 · Jismoniy shaxs ID bo‘yicha yagona faol qator qaytadi"):
        row = selected_row(api, natural_person_list, "person_id", api_state["client_person_id"])
        require_fields(row, state="A")
        check("Nomi mavjud", bool(row["name"]), True)
