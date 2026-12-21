"""Uskuna talabnomasi / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.equipment import equipment_request_export
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import dated_rows, today_filter


pytestmark = pytest.mark.api_external


def run_equipment_request_export(api):
    """1. Sana oralig‘i va takrorlanmagan ID lar."""
    with allure.step("1 · Sana oralig‘i va takrorlanmagan ID lar"):
        filters = today_filter("request_date")
        reply = equipment_request_export(api, filters)
        dated_rows(reply, "equipment_request", "request_id", "request_date", filters["begin_request_date"])


case = method_case(
    run_equipment_request_export, "Uskuna talabnomasi / Eksport",
    "POS-01 · Sana oralig‘i va takrorlanmagan ID lar",
    "https://api.greenwhite.uz/#/documents-equipment/equipment-request-export",
)


@case
def test_14_equipment_request_export(api):
    run_equipment_request_export(api)
