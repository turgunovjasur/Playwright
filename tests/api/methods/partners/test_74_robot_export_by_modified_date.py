"""Shtat birligi / Eksport"""
from datetime import timedelta

import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints.partners import robot_export
from tests.api.core.public_client import check, now, records
from tests.api.core.reporting import method_case
from tests.api.helpers.catalog import create_qa_robot


pytestmark = pytest.mark.api_external


def run_robot_export_by_modified_date(api, api_state, qa_code):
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


case = method_case(
    run_robot_export_by_modified_date, "Shtat birligi / Eksport",
    "POS-03 · Yangi shtat o‘zgartirilgan sana bo‘yicha topiladi",
    "https://api.greenwhite.uz/#/references/robot-export",
)


@case
def test_74_robot_export_by_modified_date(api, api_state, qa_code):
    run_robot_export_by_modified_date(api, api_state, qa_code)
