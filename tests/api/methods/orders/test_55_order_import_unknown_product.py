"""Buyurtma / Import"""
import allure
import pytest

from tests.api.core.endpoints.orders import order_import
from tests.api.core.public_client import check
from tests.api.core.reporting import method_case
from tests.api.helpers.inventory import stock
from tests.api.helpers.reservations import stocked_sale
from tests.api.helpers.sale import order_data


pytestmark = pytest.mark.api_external


def run_order_import_unknown_product(api, smartup, qa_code):
    """1. Noma’lum mahsulot bilan buyurtma saqlanmaydi."""
    with allure.step("1 · Noma’lum mahsulot bilan buyurtma saqlanmaydi"):
        prepared, sale = stocked_sale(smartup)
        doc = order_data(prepared, sale)
        doc["order_products"][0]["product_code"] = qa_code
        api.expect_rejection(order_import, {"order": [doc]}, reference=doc["external_id"], reason=qa_code)
        check("Band qilinmagan", stock(api, prepared[3], prepared[2]), (10, 10))


case = method_case(
    run_order_import_unknown_product, "Buyurtma / Import",
    "NEG-01 · Noma’lum mahsulot bilan buyurtma saqlanmaydi",
    "https://api.greenwhite.uz/#/documents-sale/order-import",
)


@case
def test_55_order_import_unknown_product(api, smartup, qa_code):
    run_order_import_unknown_product(api, smartup, qa_code)
