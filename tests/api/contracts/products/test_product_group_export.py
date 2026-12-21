"""Mahsulotlar guruhi / Eksport · https://api.greenwhite.uz/#/references/product-group-export"""
import allure

from tests.api.methods import products
from tests.api.methods.products import product_group_export
from ..catalog import read_group, save_group
from ..checks import marks


pytestmark = marks("Mahsulotlar guruhi / Eksport")


@allure.title("Mahsulotlar guruhi / Eksport · Mahsulot guruhi kod bilan topiladi")
def test_product_group_export(api, qa_code):
    """1. Mahsulot guruhi kod bilan topiladi."""
    with allure.step("1 · Mahsulot guruhi kod bilan topiladi"):
        save_group(api, products.product_group_import, "product", qa_code)
        read_group(api, product_group_export, "product", qa_code)
