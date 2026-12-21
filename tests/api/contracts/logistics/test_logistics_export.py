"""Logistika / Eksport · https://api.greenwhite.uz/#/documents-logistics/logistics-export"""
import allure

from tests.api.methods.logistics import logistics_export
from ..checks import dated_rows, marks, today


pytestmark = marks("Logistika / Eksport")


@allure.title("Logistika / Eksport · Yetkazish sanasi bo‘yicha logistika hujjatlari")
def test_logistics_export(api):
    """1. Yetkazish sanasi bo‘yicha logistika hujjatlari."""
    with allure.step("1 · Yetkazish sanasi bo‘yicha logistika hujjatlari"):
        day = today()
        reply = logistics_export(api, {"delivery_date": day})
        dated_rows(reply, "logistics", "logistics_id", "delivery_date", day)
