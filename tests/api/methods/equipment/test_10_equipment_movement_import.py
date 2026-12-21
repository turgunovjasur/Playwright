"""Uskuna ko'chirish / Import"""
import allure
import pytest

from tests.api.core.endpoints.equipment import equipment_movement_import
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_equipment_movement_import(api, qa_equipment):
    """1. Noma’lum uskuna hujjati rad etiladi."""
    with allure.step("1 · Noma’lum uskuna hujjati rad etiladi"):
        item, stamp, room, client = qa_equipment
        item.update(movement_time=stamp, from_room_code=room, to_room_code=room,
                    from_person_code=client, to_person_code=client)
        api.expect_rejection(equipment_movement_import, {"equipment_movement": [item]},
                             reason=rf"A02-24-003.*{item['items'][0]['equipment_code']}",
                             reference=item["external_id"])


case = method_case(
    run_equipment_movement_import, "Uskuna ko'chirish / Import",
    "NEG-01 · Noma’lum uskuna hujjati rad etiladi",
    "https://api.greenwhite.uz/#/documents-equipment/equipment-movement-import",
)


@case
def test_10_equipment_movement_import(api, qa_equipment):
    run_equipment_movement_import(api, qa_equipment)
