"""Buyurtmaga ma'lumot biriktirish"""
import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints.orders import order_attach_data
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.reservations import check_reservation, stocked_sale
from tests.api.helpers.sale import change_status, draft, verify_order


pytestmark = pytest.mark.api_external


def run_order_attach_data_note(api, smartup, qa_code):
    """1. Izoh saqlanganda buyurtma summasi va statusi saqlanadi."""
    with allure.step("1 · Izoh saqlanganda buyurtma summasi va statusi saqlanadi"):
        prepared, sale = stocked_sale(smartup)
        identity = draft(api, prepared, sale)
        change_status(api, identity, "B#N")
        item = {"deal_id": identity, "note": qa_code}
        accepted(order_attach_data(api, {"order": [item]}), code=identity)
        row = verify_order(api, prepared, sale, identity, "B#N", ready=lambda doc: doc["note"] == qa_code)
        require_fields(row, note=qa_code)
        change_status(api, identity, "C")
        check_reservation(api, prepared, sale, identity, "C", 0)


case = method_case(
    run_order_attach_data_note, "Buyurtmaga ma'lumot biriktirish",
    "POS-01 · Izoh saqlanganda buyurtma summasi va statusi saqlanadi",
    "https://api.greenwhite.uz/#/documents-sale/order-attach-data",
)


@case
def test_47_order_attach_data_note(api, smartup, qa_code):
    run_order_attach_data_note(api, smartup, qa_code)
