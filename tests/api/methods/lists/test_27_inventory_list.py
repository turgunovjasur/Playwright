"""TMQ / Ro'yxat"""
import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints.lists import inventory_list
from tests.api.core.public_client import check
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import selected_row


pytestmark = pytest.mark.api_external


def run_inventory_list(api, api_state):
    """1. Mahsulot ID bo‘yicha yagona faol qator qaytadi."""
    with allure.step("1 · Mahsulot ID bo‘yicha yagona faol qator qaytadi"):
        row = selected_row(api, inventory_list, "product_id", api_state["product_id"])
        require_fields(row, state="A")
        check("Nomi mavjud", bool(row["name"]), True)


case = method_case(
    run_inventory_list, "TMQ / Ro'yxat",
    "POS-01 · Mahsulot ID bo‘yicha yagona faol qator qaytadi",
    "https://api.greenwhite.uz/#/api-v2-list/inventory-list",
)


@case
def test_27_inventory_list(api, api_state):
    run_inventory_list(api, api_state)
