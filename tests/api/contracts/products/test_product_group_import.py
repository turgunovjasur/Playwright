"""Mahsulotlar guruhi / Import · https://api.greenwhite.uz/#/references/product-group-import"""
import allure

from tests.api.methods import products
from tests.api.methods.products import product_group_import
from ..catalog import read_group, save_group
from ..checks import marks


pytestmark = marks("Mahsulotlar guruhi / Import")


@allure.title("Mahsulotlar guruhi / Import · Mahsulot guruhi ichki turi bilan saqlanadi")
def test_product_group_import(api, qa_code):
    """1. Mahsulot guruhi ichki turi bilan saqlanadi."""
    with allure.step("1 · Mahsulot guruhi ichki turi bilan saqlanadi"):
        save_group(api, product_group_import, "product", qa_code)
        read_group(api, products.product_group_export, "product", qa_code)
