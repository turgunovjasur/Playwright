"""Yuridik shaxs / Eksport · https://api.greenwhite.uz/#/references/legal-entity-export"""
import allure

from tests.api.core.public_client import one
from tests.api.methods.partners import legal_person_export
from ..checks import marks


pytestmark = marks("Yuridik shaxs / Eksport")


@allure.title("Yuridik shaxs / Eksport · Yuridik shaxs kodi bo‘yicha yagona ID topiladi")
def test_legal_person_export(api, api_state):
    """1. Yuridik shaxs kodi bo‘yicha yagona ID topiladi."""
    with allure.step("1 · Yuridik shaxs kodi bo‘yicha yagona ID topiladi"):
        code = api_state.payload("legal_person")["code"]
        reply = legal_person_export(api, {"code": code})
        one(reply, "legal_person", code=code, person_id=api_state["legal_person_id"], state="A")
