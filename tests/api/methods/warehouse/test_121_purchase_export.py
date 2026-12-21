"""Xarid / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import purchase_export
from tests.api.core.public_client import one
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_purchase_export(api, qa_purchase):
    """1. Xarid ID si va narxni qayta o‘qish."""
    with allure.step("1 · Xarid ID si va narxni qayta o‘qish"):
        prepared, (identity, line) = qa_purchase
        row = one(purchase_export(api, {"external_id": prepared[0]}), "purchase", purchase_id=identity)
        one(row, "purchase_items", purchase_item_id=line, product_code=prepared[2]["code"], price=5000, quantity=10)


case = method_case(
    run_purchase_export, "Xarid / Eksport",
    "POS-01 · Xarid ID si va narxni qayta o‘qish",
    "https://api.greenwhite.uz/#/documents-warehouse/purchase-export",
)


@case
def test_121_purchase_export(api, qa_purchase):
    run_purchase_export(api, qa_purchase)
