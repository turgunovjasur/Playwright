"""Jismoniy shaxslar / Eksport · https://api.greenwhite.uz/#/references/natural-persons-export"""
import allure

from tests.api.core.public_client import one
from tests.api.methods.partners import natural_person_export
from ..checks import marks


pytestmark = marks("Jismoniy shaxslar / Eksport")


@allure.title("Jismoniy shaxslar / Eksport · Jismoniy shaxs kodi bo‘yicha yagona ID topiladi")
def test_natural_person_export(api, api_state):
    """1. Jismoniy shaxs kodi bo‘yicha yagona ID topiladi."""
    with allure.step("1 · Jismoniy shaxs kodi bo‘yicha yagona ID topiladi"):
        code = api_state.payload("natural_client")["code"]
        reply = natural_person_export(api, {"code": code})
        one(reply, "natural_person", code=code, person_id=api_state["client_person_id"], state="A")
