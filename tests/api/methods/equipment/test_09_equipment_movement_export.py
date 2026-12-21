"""Uskunalarni ko'chirish / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.equipment import equipment_movement_export
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import dated_rows, today_filter


pytestmark = pytest.mark.api_external


def run_equipment_movement_export(api):
    """1. Sana oralig‘i va takrorlanmagan ID lar."""
    with allure.step("1 · Sana oralig‘i va takrorlanmagan ID lar"):
        filters = today_filter("movement_date")
        reply = equipment_movement_export(api, filters)
        dated_rows(reply, "equipment_movement", "movement_id", "movement_date", filters["begin_movement_date"])


case = method_case(
    run_equipment_movement_export, "Uskunalarni ko'chirish / Eksport",
    "POS-01 · Sana oralig‘i va takrorlanmagan ID lar",
    "https://api.greenwhite.uz/#/documents-equipment/equipment-movement-export",
)


@case
def test_09_equipment_movement_export(api):
    run_equipment_movement_export(api)
