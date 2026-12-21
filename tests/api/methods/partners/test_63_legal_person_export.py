"""Yuridik shaxs / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.partners import legal_person_export
from tests.api.core.public_client import one
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_legal_person_export(api, api_state):
    """1. Yuridik shaxs kodi bo‘yicha yagona ID topiladi."""
    with allure.step("1 · Yuridik shaxs kodi bo‘yicha yagona ID topiladi"):
        code = api_state.payload("legal_person")["code"]
        reply = legal_person_export(api, {"code": code})
        one(reply, "legal_person", code=code, person_id=api_state["legal_person_id"], state="A")


case = method_case(
    run_legal_person_export, "Yuridik shaxs / Eksport",
    "POS-01 · Yuridik shaxs kodi bo‘yicha yagona ID topiladi",
    "https://api.greenwhite.uz/#/references/legal-entity-export",
)


@case
def test_63_legal_person_export(api, api_state):
    run_legal_person_export(api, api_state)
