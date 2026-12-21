"""Buyurtma statusini o'zgartirish"""
import allure
import pytest

from tests.api.core.endpoints.orders import order_change_status
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.reservations import check_reservation, stocked_sale
from tests.api.helpers.sale import change_status, draft


pytestmark = pytest.mark.api_external


def run_order_change_status(api, smartup):
    """1. Qoralamadan yangi holatga o‘tish."""
    with allure.step("1 · Qoralamadan yangi holatga o‘tish"):
        prepared, sale = stocked_sale(smartup)
        identity = draft(api, prepared, sale)
        accepted(order_change_status(api, {"order": [{"deal_id": identity, "status": "B#N"}]}))
        check_reservation(api, prepared, sale, identity, "B#N", 4)
        change_status(api, identity, "C")
        check_reservation(api, prepared, sale, identity, "C", 0)


case = method_case(
    run_order_change_status, "Buyurtma statusini o'zgartirish",
    "POS-01 · Qoralamadan yangi holatga o‘tish",
    "https://api.greenwhite.uz/#/documents-sale/order-status-change",
)


@case
def test_51_order_change_status(api, smartup):
    run_order_change_status(api, smartup)
