"""Buyurtma / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.orders import order_export
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import assert_order


pytestmark = pytest.mark.api_external


def run_order_export_by_id(api, qa_order):
    """1. ID filtri aynan bitta sotuvni qaytaradi."""
    with allure.step("1 · ID filtri aynan bitta sotuvni qaytaradi"):
        prepared, sale, identity = qa_order
        reply = order_export(api, {"deal_id": identity})
        assert_order(reply, identity, sale["client"], prepared[2]["code"])


case = method_case(
    run_order_export_by_id, "Buyurtma / Eksport",
    "POS-01 · ID filtri aynan bitta sotuvni qaytaradi",
    "https://api.greenwhite.uz/#/documents-sale/order-export",
)


@case
def test_52_order_export_by_id(api, qa_order):
    run_order_export_by_id(api, qa_order)
