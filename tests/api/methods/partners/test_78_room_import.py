"""Ish zonalari / Import"""
import allure
import pytest

from tests.api.core.endpoints.partners import room_import
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_room_import(api, qa_code):
    """1. Yangi savdo zonasi saqlanadi."""
    with allure.step("1 · Yangi savdo zonasi saqlanadi"):
        room = {"code": qa_code, "room_name": qa_code, "room_kind": "S", "state": "A"}
        accepted(room_import(api, {"room": [room]}), code=qa_code)


case = method_case(
    run_room_import, "Ish zonalari / Import",
    "POS-01 · Yangi savdo zonasi saqlanadi",
    "https://api.greenwhite.uz/#/references/workspaces-import",
)


@case
def test_78_room_import(api, qa_code):
    run_room_import(api, qa_code)
