"""Uskuna talabnomasi / Import"""
import allure
import pytest

from tests.api.core.endpoints.equipment import equipment_request_import
from tests.api.core.reporting import method_case
from tests.api.helpers.equipment_setup import equipment_document, equipment_enabled, submit_equipment


pytestmark = pytest.mark.api_external


def run_equipment_request_import_create(api, smartup, qa_code):
    """1. O‘rnatish arizasi yangi holatda saqlanadi."""
    with allure.step("1 · O‘rnatish arizasi yangi holatda saqlanadi"):
        with equipment_enabled(smartup[2]):
            doc = equipment_document(smartup, qa_code, "request")
            submit_equipment(api, equipment_request_import, "request", doc)


case = method_case(
    run_equipment_request_import_create, "Uskuna talabnomasi / Import",
    "POS-01 · O‘rnatish arizasi yangi holatda saqlanadi",
    "https://api.greenwhite.uz/#/documents-equipment/equipment-request-import",
)


@case
def test_16_equipment_request_import_create(api, smartup, qa_code):
    run_equipment_request_import_create(api, smartup, qa_code)
