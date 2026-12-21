"""Buyurtma / Import"""
import allure
import pytest

from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints.orders import order_import
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.reservations import stocked_sale
from tests.api.helpers.sale import order_data, verify_order


pytestmark = pytest.mark.api_external


def run_order_import_draft(api, smartup):
    """1. Qoralama importi bitta ID qaytaradi."""
    with allure.step("1 · Qoralama importi bitta ID qaytaradi"):
        prepared, sale = stocked_sale(smartup)
        doc = order_data(prepared, sale)
        row = accepted(order_import(api, {"order": [doc]}))
        require_fields(row, external_id=doc["external_id"])
        verify_order(api, prepared, sale, positive_id(row["deal_id"]), "D")


case = method_case(
    run_order_import_draft, "Buyurtma / Import",
    "POS-01 · Qoralama importi bitta ID qaytaradi",
    "https://api.greenwhite.uz/#/documents-sale/order-import",
)


@case
def test_54_order_import_draft(api, smartup):
    run_order_import_draft(api, smartup)
