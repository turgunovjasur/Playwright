"""TMQ / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.products import inventory_export
from tests.api.core.public_client import one
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_inventory_export(api, api_state):
    """1. Kod bo‘yicha aynan tayyorlangan mahsulot topiladi."""
    with allure.step("1 · Kod bo‘yicha aynan tayyorlangan mahsulot topiladi"):
        code = api_state.payload("product")["code"]
        reply = inventory_export(api, {"code": code})
        one(reply, "inventory", code=code, product_id=api_state["product_id"], state="A")


case = method_case(
    run_inventory_export, "TMQ / Eksport",
    "POS-01 · Kod bo‘yicha aynan tayyorlangan mahsulot topiladi",
    "https://api.greenwhite.uz/#/references/inventory-export",
)


@case
def test_79_inventory_export(api, api_state):
    run_inventory_export(api, api_state)
