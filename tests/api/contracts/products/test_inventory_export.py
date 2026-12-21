"""TMQ / Eksport · https://api.greenwhite.uz/#/references/inventory-export"""
import allure

from tests.api.core.public_client import one
from tests.api.methods.products import inventory_export
from ..checks import marks


pytestmark = marks("TMQ / Eksport")


@allure.title("TMQ / Eksport · Kod bo‘yicha aynan tayyorlangan mahsulot topiladi")
def test_inventory_export(api, api_state):
    """1. Kod bo‘yicha aynan tayyorlangan mahsulot topiladi."""
    with allure.step("1 · Kod bo‘yicha aynan tayyorlangan mahsulot topiladi"):
        code = api_state.payload("product")["code"]
        reply = inventory_export(api, {"code": code})
        one(reply, "inventory", code=code, product_id=api_state["product_id"], state="A")
