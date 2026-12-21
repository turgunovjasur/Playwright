"""Buyurtma statusini o'zgartirish · https://api.greenwhite.uz/#/documents-sale/order-status-change"""
import allure

from tests.api.core.public_client import accepted
from tests.api.methods.orders import order_change_status
from tests.api.business.reservations import check_reservation, stocked_sale
from tests.api.business.sale import change_status, draft
from ..checks import marks


pytestmark = marks("Buyurtma statusini o'zgartirish")


@allure.title("Buyurtma statusini o'zgartirish · Qoralamadan yangi holatga o‘tish")
def test_order_change_status(api, smartup):
    """1. Qoralamadan yangi holatga o‘tish."""
    with allure.step("1 · Qoralamadan yangi holatga o‘tish"):
        prepared, sale = stocked_sale(smartup)
        identity = draft(api, prepared, sale)
        accepted(order_change_status(api, {"order": [{"deal_id": identity, "status": "B#N"}]}))
        check_reservation(api, prepared, sale, identity, "B#N", 4)
        change_status(api, identity, "C")
        check_reservation(api, prepared, sale, identity, "C", 0)
