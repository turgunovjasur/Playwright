"""Jismoniy shaxslar / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.partners import natural_person_export
from tests.api.core.public_client import one
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_natural_person_export(api, api_state):
    """1. Jismoniy shaxs kodi bo‘yicha yagona ID topiladi."""
    with allure.step("1 · Jismoniy shaxs kodi bo‘yicha yagona ID topiladi"):
        code = api_state.payload("natural_client")["code"]
        reply = natural_person_export(api, {"code": code})
        one(reply, "natural_person", code=code, person_id=api_state["client_person_id"], state="A")


case = method_case(
    run_natural_person_export, "Jismoniy shaxslar / Eksport",
    "POS-01 · Jismoniy shaxs kodi bo‘yicha yagona ID topiladi",
    "https://api.greenwhite.uz/#/references/natural-persons-export",
)


@case
def test_65_natural_person_export(api, api_state):
    run_natural_person_export(api, api_state)
