"""Ish zonalari / Eksport · https://api.greenwhite.uz/#/references/workspaces-export"""
import allure

from tests.api.core.public_client import one
from tests.api.methods.partners import room_export
from ..checks import marks


pytestmark = marks("Ish zonalari / Eksport")


@allure.title("Ish zonalari / Eksport · Zona uchun kod va ID mos")
def test_room_export(api, api_state):
    """1. Zona uchun kod va ID mos."""
    with allure.step("1 · Zona uchun kod va ID mos"):
        code = api_state.payload("room")["code"]
        reply = room_export(api, {"code": code})
        one(reply, "room", room_code=code, room_id=api_state["room_id"], state="A")
