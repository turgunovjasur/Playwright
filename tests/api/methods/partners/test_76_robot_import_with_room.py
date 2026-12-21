"""Shtat birligi / Import"""
import allure
import pytest

from tests.api.core.endpoints import partners
from tests.api.core.public_client import one
from tests.api.core.reporting import method_case
from tests.api.helpers.catalog import create_qa_robot


pytestmark = pytest.mark.api_external


def run_robot_import_with_room(api, api_state, qa_code):
    """1. Yangi shtat faqat berilgan QA zonasiga birikadi."""
    with allure.step("1 · Yangi shtat faqat berilgan QA zonasiga birikadi"):
        room = api_state.payload("room")["code"]
        identity = create_qa_robot(api, api_state, qa_code)
        reply = partners.robot_export(api, {"robot_id": identity})
        saved = one(reply, "robot", robot_id=identity, code=qa_code, robot_name=qa_code, state="A")
        one(saved, "rooms", room_code=room)


case = method_case(
    run_robot_import_with_room, "Shtat birligi / Import",
    "POS-01 · Yangi shtat faqat berilgan QA zonasiga birikadi",
    "https://api.greenwhite.uz/#/references/robot-import",
)


@case
def test_76_robot_import_with_room(api, api_state, qa_code):
    run_robot_import_with_room(api, api_state, qa_code)
