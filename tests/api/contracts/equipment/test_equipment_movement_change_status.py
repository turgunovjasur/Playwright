"""Uskunalarni ko'chirish statusini o'zgartirish · https://api.greenwhite.uz/#/documents-equipment/equipment-movement-status-change"""
import allure

from tests.api.methods import equipment
from tests.api.methods.equipment import equipment_movement_change_status
from ..checks import marks
from ..equipment_setup import cancel_equipment, equipment_document, equipment_enabled, submit_equipment


pytestmark = marks("Uskunalarni ko'chirish statusini o'zgartirish")


@allure.title("Uskunalarni ko'chirish statusini o'zgartirish · Noma’lum ID statusni o‘zgartirmaydi")
def test_equipment_movement_change_status(api):
    """1. Noma’lum ID statusni o‘zgartirmaydi."""
    with allure.step("1 · Noma’lum ID statusni o‘zgartirmaydi"):
        item = {"movement_id": -1, "status": "L"}
        api.expect_rejection(equipment_movement_change_status, {"equipment_movement": [item]},
                             reason=r"not found|не найден|no_data_found|movement|заявк|перемещен")


@allure.title("Uskunalarni ko'chirish statusini o'zgartirish · Uskuna ko‘chirish hujjati bekor qilinadi")
def test_equipment_movement_change_status_cancel(api, smartup, qa_code):
    """1. Uskuna ko‘chirish hujjati bekor qilinadi."""
    with allure.step("1 · Uskuna ko‘chirish hujjati bekor qilinadi"):
        with equipment_enabled(smartup[2]):
            doc = equipment_document(smartup, qa_code, "movement")
            identity = submit_equipment(api, equipment.equipment_movement_import, "movement", doc)
            cancel_equipment(api, equipment_movement_change_status, "movement", doc, identity)
