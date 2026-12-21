"""Buyurtmaga ma'lumot biriktirish"""
import allure
import pytest

from tests.api.core.endpoints.orders import order_attach_data
from tests.api.core.reporting import method_case
from tests.api.helpers.reservations import stocked_sale
from tests.api.helpers.sale import draft, verify_order


pytestmark = pytest.mark.api_external


def run_order_attach_data_unknown_vehicle(api, smartup, qa_code):
    """1. Noma’lum transportni biriktirish rad etiladi."""
    with allure.step("1 · Noma’lum transportni biriktirish rad etiladi"):
        prepared, sale = stocked_sale(smartup)
        identity = draft(api, prepared, sale)
        item = {"deal_id": identity, "van_code": qa_code}
        api.expect_rejection(order_attach_data, {"order": [item]}, reference=identity, reason=r"транспорт|автомоб|машин|vehicle|van")
        verify_order(api, prepared, sale, identity, "D")


case = method_case(
    run_order_attach_data_unknown_vehicle, "Buyurtmaga ma'lumot biriktirish",
    "NEG-01 · Noma’lum transportni biriktirish rad etiladi",
    "https://api.greenwhite.uz/#/documents-sale/order-attach-data",
)


@case
def test_46_order_attach_data_unknown_vehicle(api, smartup, qa_code):
    run_order_attach_data_unknown_vehicle(api, smartup, qa_code)
