"""TMQ / Ro'yxat · https://api.greenwhite.uz/#/api-v2-list/inventory-list"""
import allure

from tests.api.core.client import require_fields
from tests.api.core.public_client import check
from tests.api.methods.lists import inventory_list
from ..checks import marks, selected_row


pytestmark = marks("TMQ / Ro'yxat")


@allure.title("TMQ / Ro'yxat · Mahsulot ID bo‘yicha yagona faol qator qaytadi")
def test_inventory_list(api, api_state):
    """1. Mahsulot ID bo‘yicha yagona faol qator qaytadi."""
    with allure.step("1 · Mahsulot ID bo‘yicha yagona faol qator qaytadi"):
        row = selected_row(api, inventory_list, "product_id", api_state["product_id"])
        require_fields(row, state="A")
        check("Nomi mavjud", bool(row["name"]), True)
