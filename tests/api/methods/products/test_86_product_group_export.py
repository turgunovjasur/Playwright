"""Mahsulotlar guruhi / Eksport"""
import allure
import pytest

from tests.api.core.endpoints import products
from tests.api.core.endpoints.products import product_group_export
from tests.api.core.reporting import method_case
from tests.api.helpers.catalog import read_group, save_group


pytestmark = pytest.mark.api_external


def run_product_group_export(api, qa_code):
    """1. Mahsulot guruhi kod bilan topiladi."""
    with allure.step("1 · Mahsulot guruhi kod bilan topiladi"):
        save_group(api, products.product_group_import, "product", qa_code)
        read_group(api, product_group_export, "product", qa_code)


case = method_case(
    run_product_group_export, "Mahsulotlar guruhi / Eksport",
    "POS-01 · Mahsulot guruhi kod bilan topiladi",
    "https://api.greenwhite.uz/#/references/product-group-export",
)


@case
def test_86_product_group_export(api, qa_code):
    run_product_group_export(api, qa_code)
