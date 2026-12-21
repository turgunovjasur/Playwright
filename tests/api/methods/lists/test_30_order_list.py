"""Buyurtma / Ro'yxat"""
import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints.lists import order_list
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import selected_row


pytestmark = pytest.mark.api_external


def run_order_list(api, qa_order):
    """1. ID bo‘yicha buyurtmaning egasi va holati mos."""
    with allure.step("1 · ID bo‘yicha buyurtmaning egasi va holati mos"):
        _, sale, identity = qa_order
        row = selected_row(api, order_list, "deal_id", identity)
        require_fields(row, person_id=sale["person_id"], status="A")


case = method_case(
    run_order_list, "Buyurtma / Ro'yxat",
    "POS-01 · ID bo‘yicha buyurtmaning egasi va holati mos",
    "https://api.greenwhite.uz/#/api-v2-list/order-list",
)


@case
def test_30_order_list(api, qa_order):
    run_order_list(api, qa_order)
