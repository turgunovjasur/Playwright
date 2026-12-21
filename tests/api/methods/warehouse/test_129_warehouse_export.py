"""Ombor / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import warehouse_export
from tests.api.core.public_client import one
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_warehouse_export(api, api_state):
    """1. Asosiy omborni ID orqali topish."""
    with allure.step("1 · Asosiy omborni ID orqali topish"):
        identity = api_state["warehouse_id"]
        one(warehouse_export(api, {"warehouse_id": identity}), "warehouse", warehouse_id=identity, state="A")


case = method_case(
    run_warehouse_export, "Ombor / Eksport",
    "POS-01 · Asosiy omborni ID orqali topish",
    "https://api.greenwhite.uz/#/documents-warehouse/warehouse-export",
)


@case
def test_129_warehouse_export(api, api_state):
    run_warehouse_export(api, api_state)
