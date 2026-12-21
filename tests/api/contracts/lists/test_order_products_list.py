"""Buyurtma mahsulotlari / Ro'yxat · https://api.greenwhite.uz/#/api-v2-list/order-products-list"""
import allure

from tests.api.core.client import require_fields
from tests.api.core.public_client import check
from tests.api.methods.lists import order_products_list
from tests.api.business.order_lists import product_tuple
from ..checks import list_page, marks


pytestmark = marks("Buyurtma mahsulotlari / Ro'yxat")


@allure.title("Buyurtma mahsulotlari / Ro'yxat · Buyurtma ID bo‘yicha faqat o‘z mahsuloti chiqadi")
def test_order_products_list(api, qa_order):
    """1. Buyurtma ID bo‘yicha faqat o‘z mahsuloti chiqadi."""
    with allure.step("1 · Buyurtma ID bo‘yicha faqat o‘z mahsuloti chiqadi"):
        prepared, _, identity = qa_order
        reply = order_products_list(api, {"deal_ids": [identity]}, headers={"limit": "2"})
        line, = list_page(reply, "product_unit_id")
        require_fields(line, deal_id=identity)
        check("Mahsulot, son va narx", product_tuple(line), (prepared[2]["id"], 4, 7000))
