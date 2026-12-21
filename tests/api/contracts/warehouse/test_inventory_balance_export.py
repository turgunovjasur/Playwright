"""TMQ qoldig'i / Eksport · https://api.greenwhite.uz/#/api-v2-sale/inventory-balance-export"""
import allure

from tests.api.core.client import require_fields
from tests.api.core.public_client import check, records
from tests.api.business.inventory import quantity
from tests.api.methods.warehouse import inventory_balance_export
from ..checks import marks


pytestmark = marks("TMQ erkin qoldig‘i / Eksport V2")


@allure.title("TMQ qoldig'i / Eksport · Sotuvdan keyin ombordagi erkin qoldiq oltita")
def test_inventory_balance_export(api, qa_order):
    """1. Sotuvdan keyin ombordagi erkin qoldiq oltita."""
    with allure.step("1 · Sotuvdan keyin ombordagi erkin qoldiq oltita"):
        _, _, goods, warehouse = qa_order[0]
        reply = inventory_balance_export(api, {"warehouse_code": warehouse["code"], "inventory_kind": "G"})
        require_fields(reply, warehouse_code=warehouse["code"])
        rows = records(reply, "balance", ("product_id", "inventory_code", "quantity"))
        check("Erkin qoldiq", quantity(rows, warehouse, goods, v2=True), 6)
