"""Buyurtma / Ro'yxat · https://api.greenwhite.uz/#/api-v2-list/order-list"""
import allure

from tests.api.core.client import require_fields
from tests.api.methods.lists import order_list
from ..checks import marks, selected_row


pytestmark = marks("Buyurtma / Ro'yxat")


@allure.title("Buyurtma / Ro'yxat · ID bo‘yicha buyurtmaning egasi va holati mos")
def test_order_list(api, qa_order):
    """1. ID bo‘yicha buyurtmaning egasi va holati mos."""
    with allure.step("1 · ID bo‘yicha buyurtmaning egasi va holati mos"):
        _, sale, identity = qa_order
        row = selected_row(api, order_list, "deal_id", identity)
        require_fields(row, person_id=sale["person_id"], status="A")
