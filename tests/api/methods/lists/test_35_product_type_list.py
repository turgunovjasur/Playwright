"""Mahsulot turi / Ro'yxat"""
import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints.lists import product_type_list
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import selected_row


pytestmark = pytest.mark.api_external


def run_product_type_list(api, qa_product_group, qa_code):
    """1. Mahsulot turi o‘z guruhiga bog‘langan."""
    with allure.step("1 · Mahsulot turi o‘z guruhiga bog‘langan"):
        group_id, type_id = qa_product_group
        row = selected_row(api, product_type_list, "product_type_id", type_id)
        require_fields(row, product_group_id=group_id, code=qa_code + "T", state="A")


case = method_case(
    run_product_type_list, "Mahsulot turi / Ro'yxat",
    "POS-01 · Mahsulot turi o‘z guruhiga bog‘langan",
    "https://api.greenwhite.uz/#/api-v2-list/product-type-list",
)


@case
def test_35_product_type_list(api, qa_product_group, qa_code):
    run_product_type_list(api, qa_product_group, qa_code)
