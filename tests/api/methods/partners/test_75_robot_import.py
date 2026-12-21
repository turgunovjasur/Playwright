"""Shtat birligi / Import"""
import allure
import pytest

from tests.api.core.endpoints.partners import robot_import
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_robot_import(api, qa_code):
    """1. Noma’lum zona bilan shtat ochilmaydi."""
    with allure.step("1 · Noma’lum zona bilan shtat ochilmaydi"):
        item = {"code": qa_code, "robot_name": qa_code, "state": "A", "rooms": [{"room_code": qa_code}]}
        api.expect_rejection(robot_import, {"robot": [item]},
                             reason=r"room|зон|хона|zona", reference=qa_code)


case = method_case(
    run_robot_import, "Shtat birligi / Import",
    "NEG-01 · Noma’lum zona bilan shtat ochilmaydi",
    "https://api.greenwhite.uz/#/references/robot-import",
)


@case
def test_75_robot_import(api, qa_code):
    run_robot_import(api, qa_code)
