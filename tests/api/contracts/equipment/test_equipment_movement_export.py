"""Uskunalarni ko'chirish / Eksport · https://api.greenwhite.uz/#/documents-equipment/equipment-movement-export"""
import allure

from tests.api.methods.equipment import equipment_movement_export
from ..checks import dated_rows, marks, today_filter


pytestmark = marks("Uskunalarni ko'chirish / Eksport")


@allure.title("Uskunalarni ko'chirish / Eksport · Sana oralig‘i va takrorlanmagan ID lar")
def test_equipment_movement_export(api):
    """1. Sana oralig‘i va takrorlanmagan ID lar."""
    with allure.step("1 · Sana oralig‘i va takrorlanmagan ID lar"):
        filters = today_filter("movement_date")
        reply = equipment_movement_export(api, filters)
        dated_rows(reply, "equipment_movement", "movement_id", "movement_date", filters["begin_movement_date"])
