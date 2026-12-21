"""Uskuna talabnomasi / Eksport · https://api.greenwhite.uz/#/documents-equipment/equipment-request-export"""
import allure

from tests.api.methods.equipment import equipment_request_export
from ..checks import dated_rows, marks, today_filter


pytestmark = marks("Uskuna talabnomasi / Eksport")


@allure.title("Uskuna talabnomasi / Eksport · Sana oralig‘i va takrorlanmagan ID lar")
def test_equipment_request_export(api):
    """1. Sana oralig‘i va takrorlanmagan ID lar."""
    with allure.step("1 · Sana oralig‘i va takrorlanmagan ID lar"):
        filters = today_filter("request_date")
        reply = equipment_request_export(api, filters)
        dated_rows(reply, "equipment_request", "request_id", "request_date", filters["begin_request_date"])
