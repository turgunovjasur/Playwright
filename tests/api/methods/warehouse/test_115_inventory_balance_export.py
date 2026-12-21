"""TMQ erkin qoldig‘i / Eksport V2"""
import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints.warehouse import inventory_balance_export
from tests.api.core.public_client import check, records
from tests.api.core.reporting import method_case
from tests.api.helpers.inventory import quantity


pytestmark = pytest.mark.api_external


def run_inventory_balance_export(api, qa_order):
    """1. Sotuvdan keyin ombordagi erkin qoldiq oltita."""
    with allure.step("1 · Sotuvdan keyin ombordagi erkin qoldiq oltita"):
        _, _, goods, warehouse = qa_order[0]
        reply = inventory_balance_export(api, {"warehouse_code": warehouse["code"], "inventory_kind": "G"})
        require_fields(reply, warehouse_code=warehouse["code"])
        rows = records(reply, "balance", ("product_id", "inventory_code", "quantity"))
        check("Erkin qoldiq", quantity(rows, warehouse, goods, v2=True), 6)


case = method_case(
    run_inventory_balance_export, "TMQ erkin qoldig‘i / Eksport V2",
    "POS-01 · Sotuvdan keyin ombordagi erkin qoldiq oltita",
    "https://api.greenwhite.uz/#/api-v2-sale/inventory-balance-export",
)


@case
def test_115_inventory_balance_export(api, qa_order):
    run_inventory_balance_export(api, qa_order)
