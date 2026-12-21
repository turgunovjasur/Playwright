"""Narx turi / Import · https://api.greenwhite.uz/#/references/price-type-import"""
import allure

from tests.api.core.public_client import accepted
from tests.api.methods.products import price_type_import
from ..checks import marks


pytestmark = marks("Narx turi / Import")


@allure.title("Narx turi / Import · Yangi sotuv narxi turi so‘mda saqlanadi")
def test_price_type_import(api, qa_code):
    """1. Yangi sotuv narxi turi so‘mda saqlanadi."""
    with allure.step("1 · Yangi sotuv narxi turi so‘mda saqlanadi"):
        item = {"code": qa_code, "name": qa_code, "short_name": qa_code, "price_type_kind": "S",
                "currency_code": "860", "with_card": "N", "state": "A"}
        accepted(price_type_import(api, {"price_type": [item]}), code=qa_code)
