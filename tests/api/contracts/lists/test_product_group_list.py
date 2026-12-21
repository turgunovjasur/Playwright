"""Mahsulotlar guruhi / Ro'yxat · https://api.greenwhite.uz/#/api-v2-list/product-group-list"""
import allure

from tests.api.core.client import require_fields
from tests.api.methods.lists import product_group_list
from ..checks import marks, selected_row


pytestmark = marks("Mahsulotlar guruhi / Ro'yxat")


@allure.title("Mahsulotlar guruhi / Ro'yxat · Mahsulot guruhi ID bo‘yicha topiladi")
def test_product_group_list(api, qa_product_group, qa_code):
    """1. Mahsulot guruhi ID bo‘yicha topiladi."""
    with allure.step("1 · Mahsulot guruhi ID bo‘yicha topiladi"):
        group_id, _ = qa_product_group
        row = selected_row(api, product_group_list, "product_group_id", group_id)
        require_fields(row, code=qa_code, name=qa_code, state="A")
