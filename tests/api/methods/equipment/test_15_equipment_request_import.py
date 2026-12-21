"""Uskuna talabnomasi / Import"""
import allure
import pytest

from tests.api.core.endpoints.equipment import equipment_request_import
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_equipment_request_import(api, qa_equipment):
    """1. Noma’lum uskuna hujjati rad etiladi."""
    with allure.step("1 · Noma’lum uskuna hujjati rad etiladi"):
        item, stamp, room, client = qa_equipment
        item.update(request_time=stamp, room_code=room, person_code=client, request_kind="I")
        api.expect_rejection(equipment_request_import, {"equipment_request": [item]},
                             reason=rf"A02-24-003.*{item['items'][0]['equipment_code']}",
                             reference=item["external_id"])


case = method_case(
    run_equipment_request_import, "Uskuna talabnomasi / Import",
    "NEG-01 · Noma’lum uskuna hujjati rad etiladi",
    "https://api.greenwhite.uz/#/documents-equipment/equipment-request-import",
)


@case
def test_15_equipment_request_import(api, qa_equipment):
    run_equipment_request_import(api, qa_equipment)
