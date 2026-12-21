"""Ombor / Eksport · https://api.greenwhite.uz/#/documents-warehouse/warehouse-export"""
import allure

from tests.api.core.public_client import one
from tests.api.methods.warehouse import warehouse_export
from ..checks import marks


pytestmark = marks("Ombor / Eksport")


@allure.title("Ombor / Eksport · Asosiy omborni ID orqali topish")
def test_warehouse_export(api, api_state):
    """1. Asosiy omborni ID orqali topish."""
    with allure.step("1 · Asosiy omborni ID orqali topish"):
        identity = api_state["warehouse_id"]
        one(warehouse_export(api, {"warehouse_id": identity}), "warehouse", warehouse_id=identity, state="A")
