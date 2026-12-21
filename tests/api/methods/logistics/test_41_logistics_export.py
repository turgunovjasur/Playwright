"""Logistika / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.logistics import logistics_export
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import dated_rows, today


pytestmark = pytest.mark.api_external


def run_logistics_export(api):
    """1. Yetkazish sanasi bo‘yicha logistika hujjatlari."""
    with allure.step("1 · Yetkazish sanasi bo‘yicha logistika hujjatlari"):
        day = today()
        reply = logistics_export(api, {"delivery_date": day})
        dated_rows(reply, "logistics", "logistics_id", "delivery_date", day)


case = method_case(
    run_logistics_export, "Logistika / Eksport",
    "POS-01 · Yetkazish sanasi bo‘yicha logistika hujjatlari",
    "https://api.greenwhite.uz/#/documents-logistics/logistics-export",
)


@case
def test_41_logistics_export(api):
    run_logistics_export(api)
