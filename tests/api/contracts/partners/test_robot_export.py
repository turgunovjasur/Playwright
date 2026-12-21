"""Shtat birligi / Eksport · https://api.greenwhite.uz/#/references/robot-export"""
from datetime import timedelta

import allure

from tests.api.core.client import require_fields
from tests.api.core import pending
from tests.api.core.public_client import check, now, one, records
from tests.api.methods.partners import robot_export
from ..catalog import create_qa_robot
from ..checks import marks


pytestmark = marks("Shtat birligi / Eksport")


@pending.robot_code
@allure.title("Shtat birligi / Eksport · Shtat uchun kod va ID mos")
def test_robot_export(api, api_state):
    """1. Shtat uchun kod va ID mos."""
    with allure.step("1 · Shtat uchun kod va ID mos"):
        code = api_state.payload("robot")["code"]
        reply = robot_export(api, {"code": code})
        one(reply, "robot", code=code, robot_id=api_state["robot_id"], state="A")


@allure.title("Shtat birligi / Eksport · ID bo‘yicha aynan tayyorlangan shtat qaytadi")
def test_robot_export_by_id(api, api_state):
    """1. ID bo‘yicha aynan tayyorlangan shtat qaytadi."""
    with allure.step("1 · ID bo‘yicha aynan tayyorlangan shtat qaytadi"):
        identity = api_state["robot_id"]
        reply = robot_export(api, {"robot_id": identity})
        one(reply, "robot", code=api_state.payload("robot")["code"], robot_id=identity, state="A")


@allure.title("Shtat birligi / Eksport · Yangi shtat o‘zgartirilgan sana bo‘yicha topiladi")
def test_robot_export_by_modified_date(api, api_state, qa_code):
    """1. Shtat yaratish. 2. Sana bo‘yicha topish. 3. Oldingi kunda chiqmasligini tekshirish."""
    def matching(first, last):
        reply = robot_export(api, {"begin_modified_on": first.strftime("%d.%m.%Y"),
                                   "end_modified_on": last.strftime("%d.%m.%Y")})
        return [r for r in records(reply, "robot", ("code", "robot_id")) if r["code"] == qa_code]

    with allure.step("1 · Hozirgi filialda yangi harf va raqamli QA shtati yaratish"):
        start = now().date()
        identity = create_qa_robot(api, api_state, qa_code)
    with allure.step("2 · Sana bo‘yicha yuklangan ro‘yxatdan aynan shu shtat kodini topish"):
        found = matching(start, now().date())
        check("Kod bilan bitta shtat", len(found), 1)
        require_fields(found[0], robot_id=identity, robot_name=qa_code, state="A")
    with allure.step("3 · Yaratilishidan oldingi kun natijasida bu kod yo‘q"):
        previous = start - timedelta(days=1)
        check("Oldingi kun", matching(previous, previous), [])
