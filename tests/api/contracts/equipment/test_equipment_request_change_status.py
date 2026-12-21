"""Uskuna arizasi holatini o'zgartirish · https://api.greenwhite.uz/#/documents-equipment/equipment-request-status-change"""
import allure

from tests.api.methods import equipment
from tests.api.methods.equipment import equipment_request_change_status
from ..checks import marks
from ..equipment_setup import cancel_equipment, equipment_document, equipment_enabled, submit_equipment


pytestmark = marks("Uskuna arizasi holatini o'zgartirish")


@allure.title("Uskuna arizasi holatini o'zgartirish · Noma’lum ID statusni o‘zgartirmaydi")
def test_equipment_request_change_status(api):
    """1. Noma’lum ID statusni o‘zgartirmaydi."""
    with allure.step("1 · Noma’lum ID statusni o‘zgartirmaydi"):
        item = {"request_id": -1, "status": "F"}
        api.expect_rejection(equipment_request_change_status, {"equipment_request": [item]},
                             reason=r"not found|не найден|no_data_found|request|заявк|перемещен")


@allure.title("Uskuna arizasi holatini o'zgartirish · O‘rnatish arizasi bekor qilinadi")
def test_equipment_request_change_status_cancel(api, smartup, qa_code):
    """1. O‘rnatish arizasi bekor qilinadi."""
    with allure.step("1 · O‘rnatish arizasi bekor qilinadi"):
        with equipment_enabled(smartup[2]):
            doc = equipment_document(smartup, qa_code, "request")
            identity = submit_equipment(api, equipment.equipment_request_import, "request", doc)
            cancel_equipment(api, equipment_request_change_status, "request", doc, identity)
