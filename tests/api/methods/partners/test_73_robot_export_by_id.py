"""Shtat birligi / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.partners import robot_export
from tests.api.core.public_client import one
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_robot_export_by_id(api, api_state):
    """1. ID bo‘yicha aynan tayyorlangan shtat qaytadi."""
    with allure.step("1 · ID bo‘yicha aynan tayyorlangan shtat qaytadi"):
        identity = api_state["robot_id"]
        reply = robot_export(api, {"robot_id": identity})
        one(reply, "robot", code=api_state.payload("robot")["code"], robot_id=identity, state="A")


case = method_case(
    run_robot_export_by_id, "Shtat birligi / Eksport",
    "POS-02 · ID bo‘yicha aynan tayyorlangan shtat qaytadi",
    "https://api.greenwhite.uz/#/references/robot-export",
)


@case
def test_73_robot_export_by_id(api, api_state):
    run_robot_export_by_id(api, api_state)
