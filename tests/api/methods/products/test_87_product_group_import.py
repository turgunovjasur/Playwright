"""Mahsulotlar guruhi / Import"""
import allure
import pytest

from tests.api.core.endpoints import products
from tests.api.core.endpoints.products import product_group_import
from tests.api.core.reporting import method_case
from tests.api.helpers.catalog import read_group, save_group


pytestmark = pytest.mark.api_external


def run_product_group_import(api, qa_code):
    """1. Mahsulot guruhi ichki turi bilan saqlanadi."""
    with allure.step("1 · Mahsulot guruhi ichki turi bilan saqlanadi"):
        save_group(api, product_group_import, "product", qa_code)
        read_group(api, products.product_group_export, "product", qa_code)


case = method_case(
    run_product_group_import, "Mahsulotlar guruhi / Import",
    "POS-01 · Mahsulot guruhi ichki turi bilan saqlanadi",
    "https://api.greenwhite.uz/#/references/product-group-import",
)


@case
def test_87_product_group_import(api, qa_code):
    run_product_group_import(api, qa_code)
