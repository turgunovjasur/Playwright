"""Uskuna arizasi holatini o'zgartirish"""
import allure
import pytest

from tests.api.core.endpoints.equipment import equipment_request_change_status
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_equipment_request_change_status(api):
    """1. Noma’lum ID statusni o‘zgartirmaydi."""
    with allure.step("1 · Noma’lum ID statusni o‘zgartirmaydi"):
        item = {"request_id": -1, "status": "F"}
        api.expect_rejection(equipment_request_change_status, {"equipment_request": [item]},
                             reason=r"not found|не найден|no_data_found|request|заявк|перемещен")


case = method_case(
    run_equipment_request_change_status, "Uskuna arizasi holatini o'zgartirish",
    "NEG-01 · Noma’lum ID statusni o‘zgartirmaydi",
    "https://api.greenwhite.uz/#/documents-equipment/equipment-request-status-change",
)


@case
def test_12_equipment_request_change_status(api):
    run_equipment_request_change_status(api)
