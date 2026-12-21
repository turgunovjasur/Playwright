"""Buyurtma / Import · https://api.greenwhite.uz/#/documents-sale/order-import"""
import allure

from tests.api.core.client import positive_id, require_fields
from tests.api.core.public_client import accepted, check
from tests.api.business.inventory import stock
from tests.api.methods.orders import order_import
from tests.api.business.reservations import stocked_sale
from tests.api.business.sale import order_data, verify_order
from ..checks import marks


pytestmark = marks("Buyurtma / Import")


@allure.title("Buyurtma / Import · Qoralama importi bitta ID qaytaradi")
def test_order_import_draft(api, smartup):
    """1. Qoralama importi bitta ID qaytaradi."""
    with allure.step("1 · Qoralama importi bitta ID qaytaradi"):
        prepared, sale = stocked_sale(smartup)
        doc = order_data(prepared, sale)
        row = accepted(order_import(api, {"order": [doc]}))
        require_fields(row, external_id=doc["external_id"])
        verify_order(api, prepared, sale, positive_id(row["deal_id"]), "D")


@allure.title("Buyurtma / Import · Noma’lum mahsulot bilan buyurtma saqlanmaydi")
def test_order_import_unknown_product(api, smartup, qa_code):
    """1. Noma’lum mahsulot bilan buyurtma saqlanmaydi."""
    with allure.step("1 · Noma’lum mahsulot bilan buyurtma saqlanmaydi"):
        prepared, sale = stocked_sale(smartup)
        doc = order_data(prepared, sale)
        doc["order_products"][0]["product_code"] = qa_code
        api.expect_rejection(order_import, {"order": [doc]}, reference=doc["external_id"], reason=qa_code)
        check("Band qilinmagan", stock(api, prepared[3], prepared[2]), (10, 10))
