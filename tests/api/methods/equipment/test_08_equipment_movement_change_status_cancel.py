"""Uskunalarni ko'chirish statusini o'zgartirish"""
import allure
import pytest

from tests.api.core.endpoints import equipment
from tests.api.core.endpoints.equipment import equipment_movement_change_status
from tests.api.core.reporting import method_case
from tests.api.helpers.equipment_setup import (
    cancel_equipment, equipment_document, equipment_enabled, submit_equipment,
)


pytestmark = pytest.mark.api_external


def run_equipment_movement_change_status_cancel(api, smartup, qa_code):
    """1. Uskuna ko‘chirish hujjati bekor qilinadi."""
    with allure.step("1 · Uskuna ko‘chirish hujjati bekor qilinadi"):
        with equipment_enabled(smartup[2]):
            doc = equipment_document(smartup, qa_code, "movement")
            identity = submit_equipment(api, equipment.equipment_movement_import, "movement", doc)
            cancel_equipment(api, equipment_movement_change_status, "movement", doc, identity)


case = method_case(
    run_equipment_movement_change_status_cancel, "Uskunalarni ko'chirish statusini o'zgartirish",
    "POS-01 · Uskuna ko‘chirish hujjati bekor qilinadi",
    "https://api.greenwhite.uz/#/documents-equipment/equipment-movement-status-change",
)


@case
def test_08_equipment_movement_change_status_cancel(api, smartup, qa_code):
    run_equipment_movement_change_status_cancel(api, smartup, qa_code)
