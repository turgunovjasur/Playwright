"""Xarid / Eksport · https://api.greenwhite.uz/#/documents-warehouse/purchase-export"""
import allure

from tests.api.core.public_client import one
from tests.api.methods.warehouse import purchase_export
from ..checks import marks


pytestmark = marks("Xarid / Eksport")


@allure.title("Xarid / Eksport · Xarid ID si va narxni qayta o‘qish")
def test_purchase_export(api, qa_purchase):
    """1. Xarid ID si va narxni qayta o‘qish."""
    with allure.step("1 · Xarid ID si va narxni qayta o‘qish"):
        prepared, (identity, line) = qa_purchase
        row = one(purchase_export(api, {"external_id": prepared[0]}), "purchase", purchase_id=identity)
        one(row, "purchase_items", purchase_item_id=line, product_code=prepared[2]["code"], price=5000, quantity=10)
