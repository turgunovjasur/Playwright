"""Ish zonalari / Import · https://api.greenwhite.uz/#/references/workspaces-import"""
import allure

from tests.api.core.public_client import accepted
from tests.api.methods.partners import room_import
from ..checks import marks


pytestmark = marks("Ish zonalari / Import")


@allure.title("Ish zonalari / Import · Yangi savdo zonasi saqlanadi")
def test_room_import(api, qa_code):
    """1. Yangi savdo zonasi saqlanadi."""
    with allure.step("1 · Yangi savdo zonasi saqlanadi"):
        room = {"code": qa_code, "room_name": qa_code, "room_kind": "S", "state": "A"}
        accepted(room_import(api, {"room": [room]}), code=qa_code)
