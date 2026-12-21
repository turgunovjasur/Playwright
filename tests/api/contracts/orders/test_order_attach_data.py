"""Buyurtmaga ma'lumot biriktirish · https://api.greenwhite.uz/#/documents-sale/order-attach-data"""
import allure

from tests.api.core.client import require_fields
from tests.api.core.public_client import accepted
from tests.api.methods.orders import order_attach_data
from tests.api.business.reservations import check_reservation, stocked_sale
from tests.api.business.sale import change_status, draft, verify_order
from ..checks import marks


pytestmark = marks("Buyurtmaga ma'lumot biriktirish")


@allure.title("Buyurtmaga ma'lumot biriktirish · Noma’lum transportni biriktirish rad etiladi")
def test_order_attach_data_unknown_vehicle(api, smartup, qa_code):
    """1. Noma’lum transportni biriktirish rad etiladi."""
    with allure.step("1 · Noma’lum transportni biriktirish rad etiladi"):
        prepared, sale = stocked_sale(smartup)
        identity = draft(api, prepared, sale)
        item = {"deal_id": identity, "van_code": qa_code}
        api.expect_rejection(order_attach_data, {"order": [item]}, reference=identity, reason=r"транспорт|автомоб|машин|vehicle|van")
        verify_order(api, prepared, sale, identity, "D")


@allure.title("Buyurtmaga ma'lumot biriktirish · Izoh saqlanganda buyurtma summasi va statusi saqlanadi")
def test_order_attach_data_note(api, smartup, qa_code):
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
