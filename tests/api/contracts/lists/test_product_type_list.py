"""Mahsulot turi / Ro'yxat · https://api.greenwhite.uz/#/api-v2-list/product-type-list"""
import allure

from tests.api.core.client import require_fields
from tests.api.methods.lists import product_type_list
from ..checks import marks, selected_row


pytestmark = marks("Mahsulot turi / Ro'yxat")


@allure.title("Mahsulot turi / Ro'yxat · Mahsulot turi o‘z guruhiga bog‘langan")
def test_product_type_list(api, qa_product_group, qa_code):
    """1. Mahsulot turi o‘z guruhiga bog‘langan."""
    with allure.step("1 · Mahsulot turi o‘z guruhiga bog‘langan"):
        group_id, type_id = qa_product_group
        row = selected_row(api, product_type_list, "product_type_id", type_id)
        require_fields(row, product_group_id=group_id, code=qa_code + "T", state="A")
