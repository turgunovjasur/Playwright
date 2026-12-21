"""Uskuna ko'chirish / Import"""
import allure
import pytest

from tests.api.core.endpoints.equipment import equipment_movement_import
from tests.api.core.reporting import method_case
from tests.api.helpers.equipment_setup import equipment_document, equipment_enabled, submit_equipment


pytestmark = pytest.mark.api_external


def run_equipment_movement_import_create(api, smartup, qa_code):
    """1. Uskuna ko‘chirish hujjati yangi holatda saqlanadi."""
    with allure.step("1 · Uskuna ko‘chirish hujjati yangi holatda saqlanadi"):
        with equipment_enabled(smartup[2]):
            doc = equipment_document(smartup, qa_code, "movement")
            submit_equipment(api, equipment_movement_import, "movement", doc)


case = method_case(
    run_equipment_movement_import_create, "Uskuna ko'chirish / Import",
    "POS-01 · Uskuna ko‘chirish hujjati yangi holatda saqlanadi",
    "https://api.greenwhite.uz/#/documents-equipment/equipment-movement-import",
)


@case
def test_11_equipment_movement_import_create(api, smartup, qa_code):
    run_equipment_movement_import_create(api, smartup, qa_code)
