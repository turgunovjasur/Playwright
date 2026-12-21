"""Shtat birligi / Import · https://api.greenwhite.uz/#/references/robot-import"""
import allure

from tests.api.core.public_client import one
from tests.api.methods import partners
from tests.api.methods.partners import robot_import
from ..catalog import create_qa_robot
from ..checks import marks


pytestmark = marks("Shtat birligi / Import")


@allure.title("Shtat birligi / Import · Noma’lum zona bilan shtat ochilmaydi")
def test_robot_import(api, qa_code):
    """1. Noma’lum zona bilan shtat ochilmaydi."""
    with allure.step("1 · Noma’lum zona bilan shtat ochilmaydi"):
        item = {"code": qa_code, "robot_name": qa_code, "state": "A", "rooms": [{"room_code": qa_code}]}
        api.expect_rejection(robot_import, {"robot": [item]},
                             reason=r"room|зон|хона|zona", reference=qa_code)


@allure.title("Shtat birligi / Import · Yangi shtat faqat berilgan QA zonasiga birikadi")
def test_robot_import_with_room(api, api_state, qa_code):
    """1. Yangi shtat faqat berilgan QA zonasiga birikadi."""
    with allure.step("1 · Yangi shtat faqat berilgan QA zonasiga birikadi"):
        room = api_state.payload("room")["code"]
        identity = create_qa_robot(api, api_state, qa_code)
        reply = partners.robot_export(api, {"robot_id": identity})
        saved = one(reply, "robot", robot_id=identity, code=qa_code, robot_name=qa_code, state="A")
        one(saved, "rooms", room_code=room)
