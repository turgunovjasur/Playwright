"""Shtat birligi / Eksport"""
import allure
import pytest

from tests.api.core import pending
from tests.api.core.endpoints.partners import robot_export
from tests.api.core.public_client import one
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_robot_export(api, api_state):
    """1. Shtat uchun kod va ID mos."""
    with allure.step("1 · Shtat uchun kod va ID mos"):
        code = api_state.payload("robot")["code"]
        reply = robot_export(api, {"code": code})
        one(reply, "robot", code=code, robot_id=api_state["robot_id"], state="A")


case = method_case(
    run_robot_export, "Shtat birligi / Eksport",
    "POS-01 · Shtat uchun kod va ID mos",
    "https://api.greenwhite.uz/#/references/robot-export",
    pending.robot_code,
)


@case
def test_72_robot_export(api, api_state):
    run_robot_export(api, api_state)
