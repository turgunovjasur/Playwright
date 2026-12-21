"""Uskunalarni ko'chirish statusini o'zgartirish"""
import allure
import pytest

from tests.api.core.endpoints.equipment import equipment_movement_change_status
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_equipment_movement_change_status(api):
    """1. Noma’lum ID statusni o‘zgartirmaydi."""
    with allure.step("1 · Noma’lum ID statusni o‘zgartirmaydi"):
        item = {"movement_id": -1, "status": "L"}
        api.expect_rejection(equipment_movement_change_status, {"equipment_movement": [item]},
                             reason=r"not found|не найден|no_data_found|movement|заявк|перемещен")


case = method_case(
    run_equipment_movement_change_status, "Uskunalarni ko'chirish statusini o'zgartirish",
    "NEG-01 · Noma’lum ID statusni o‘zgartirmaydi",
    "https://api.greenwhite.uz/#/documents-equipment/equipment-movement-status-change",
)


@case
def test_07_equipment_movement_change_status(api):
    run_equipment_movement_change_status(api)
