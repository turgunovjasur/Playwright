"""Mahsulotlar guruhi / Ro'yxat"""
import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints.lists import product_group_list
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import selected_row


pytestmark = pytest.mark.api_external


def run_product_group_list(api, qa_product_group, qa_code):
    """1. Mahsulot guruhi ID bo‘yicha topiladi."""
    with allure.step("1 · Mahsulot guruhi ID bo‘yicha topiladi"):
        group_id, _ = qa_product_group
        row = selected_row(api, product_group_list, "product_group_id", group_id)
        require_fields(row, code=qa_code, name=qa_code, state="A")


case = method_case(
    run_product_group_list, "Mahsulotlar guruhi / Ro'yxat",
    "POS-01 · Mahsulot guruhi ID bo‘yicha topiladi",
    "https://api.greenwhite.uz/#/api-v2-list/product-group-list",
)


@case
def test_34_product_group_list(api, qa_product_group, qa_code):
    run_product_group_list(api, qa_product_group, qa_code)
