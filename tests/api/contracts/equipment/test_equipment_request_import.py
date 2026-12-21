"""Uskuna talabnomasi / Import · https://api.greenwhite.uz/#/documents-equipment/equipment-request-import"""
import allure

from tests.api.methods.equipment import equipment_request_import
from ..checks import marks
from ..equipment_setup import equipment_document, equipment_enabled, submit_equipment


pytestmark = marks("Uskuna talabnomasi / Import")


@allure.title("Uskuna talabnomasi / Import · Noma’lum uskuna hujjati rad etiladi")
def test_equipment_request_import(api, qa_equipment):
    """1. Noma’lum uskuna hujjati rad etiladi."""
    with allure.step("1 · Noma’lum uskuna hujjati rad etiladi"):
        item, stamp, room, client = qa_equipment
        item.update(request_time=stamp, room_code=room, person_code=client, request_kind="I")
        api.expect_rejection(equipment_request_import, {"equipment_request": [item]},
                             reason=rf"A02-24-003.*{item['items'][0]['equipment_code']}",
                             reference=item["external_id"])


@allure.title("Uskuna talabnomasi / Import · O‘rnatish arizasi yangi holatda saqlanadi")
def test_equipment_request_import_create(api, smartup, qa_code):
    """1. O‘rnatish arizasi yangi holatda saqlanadi."""
    with allure.step("1 · O‘rnatish arizasi yangi holatda saqlanadi"):
        with equipment_enabled(smartup[2]):
            doc = equipment_document(smartup, qa_code, "request")
            submit_equipment(api, equipment_request_import, "request", doc)
