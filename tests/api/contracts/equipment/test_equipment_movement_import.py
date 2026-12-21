"""Uskuna ko'chirish / Import · https://api.greenwhite.uz/#/documents-equipment/equipment-movement-import"""
import allure

from tests.api.methods.equipment import equipment_movement_import
from ..checks import marks
from ..equipment_setup import equipment_document, equipment_enabled, submit_equipment


pytestmark = marks("Uskuna ko'chirish / Import")


@allure.title("Uskuna ko'chirish / Import · Noma’lum uskuna hujjati rad etiladi")
def test_equipment_movement_import(api, qa_equipment):
    """1. Noma’lum uskuna hujjati rad etiladi."""
    with allure.step("1 · Noma’lum uskuna hujjati rad etiladi"):
        item, stamp, room, client = qa_equipment
        item.update(movement_time=stamp, from_room_code=room, to_room_code=room,
                    from_person_code=client, to_person_code=client)
        api.expect_rejection(equipment_movement_import, {"equipment_movement": [item]},
                             reason=rf"A02-24-003.*{item['items'][0]['equipment_code']}",
                             reference=item["external_id"])


@allure.title("Uskuna ko'chirish / Import · Uskuna ko‘chirish hujjati yangi holatda saqlanadi")
def test_equipment_movement_import_create(api, smartup, qa_code):
    """1. Uskuna ko‘chirish hujjati yangi holatda saqlanadi."""
    with allure.step("1 · Uskuna ko‘chirish hujjati yangi holatda saqlanadi"):
        with equipment_enabled(smartup[2]):
            doc = equipment_document(smartup, qa_code, "movement")
            submit_equipment(api, equipment_movement_import, "movement", doc)
