"""Ish zonalari / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.partners import room_export
from tests.api.core.public_client import one
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_room_export(api, api_state):
    """1. Zona uchun kod va ID mos."""
    with allure.step("1 · Zona uchun kod va ID mos"):
        code = api_state.payload("room")["code"]
        reply = room_export(api, {"code": code})
        one(reply, "room", room_code=code, room_id=api_state["room_id"], state="A")


case = method_case(
    run_room_export, "Ish zonalari / Eksport",
    "POS-01 · Zona uchun kod va ID mos",
    "https://api.greenwhite.uz/#/references/workspaces-export",
)


@case
def test_77_room_export(api, api_state):
    run_room_export(api, api_state)
