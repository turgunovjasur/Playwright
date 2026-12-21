"""Uskuna arizasi holatini o'zgartirish"""
import allure
import pytest

from tests.api.core.endpoints import equipment
from tests.api.core.endpoints.equipment import equipment_request_change_status
from tests.api.core.reporting import method_case
from tests.api.helpers.equipment_setup import (
    cancel_equipment, equipment_document, equipment_enabled, submit_equipment,
)


pytestmark = pytest.mark.api_external


def run_equipment_request_change_status_cancel(api, smartup, qa_code):
    """1. O‘rnatish arizasi bekor qilinadi."""
    with allure.step("1 · O‘rnatish arizasi bekor qilinadi"):
        with equipment_enabled(smartup[2]):
            doc = equipment_document(smartup, qa_code, "request")
            identity = submit_equipment(api, equipment.equipment_request_import, "request", doc)
            cancel_equipment(api, equipment_request_change_status, "request", doc, identity)


case = method_case(
    run_equipment_request_change_status_cancel, "Uskuna arizasi holatini o'zgartirish",
    "POS-01 · O‘rnatish arizasi bekor qilinadi",
    "https://api.greenwhite.uz/#/documents-equipment/equipment-request-status-change",
)


@case
def test_13_equipment_request_change_status_cancel(api, smartup, qa_code):
    run_equipment_request_change_status_cancel(api, smartup, qa_code)
