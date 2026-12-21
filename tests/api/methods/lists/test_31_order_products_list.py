"""Buyurtma mahsulotlari / Ro'yxat"""
import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints.lists import order_products_list
from tests.api.core.public_client import check
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import list_page
from tests.api.helpers.order_lists import product_tuple


pytestmark = pytest.mark.api_external


def run_order_products_list(api, qa_order):
    """1. Buyurtma ID bo‘yicha faqat o‘z mahsuloti chiqadi."""
    with allure.step("1 · Buyurtma ID bo‘yicha faqat o‘z mahsuloti chiqadi"):
        prepared, _, identity = qa_order
        reply = order_products_list(api, {"deal_ids": [identity]}, headers={"limit": "2"})
        line, = list_page(reply, "product_unit_id")
        require_fields(line, deal_id=identity)
        check("Mahsulot, son va narx", product_tuple(line), (prepared[2]["id"], 4, 7000))


case = method_case(
    run_order_products_list, "Buyurtma mahsulotlari / Ro'yxat",
    "POS-01 · Buyurtma ID bo‘yicha faqat o‘z mahsuloti chiqadi",
    "https://api.greenwhite.uz/#/api-v2-list/order-products-list",
)


@case
def test_31_order_products_list(api, qa_order):
    run_order_products_list(api, qa_order)
