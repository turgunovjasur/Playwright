"""TMQ narxi / Import"""
import allure
import pytest

from tests.api.core.endpoints.products import product_price_import
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import verify_price
from tests.api.helpers.receipts import prepare


pytestmark = pytest.mark.api_external


def run_product_price_import_save(api, smartup):
    """1. Yangi mahsulot narxi eksportda mos keladi."""
    with allure.step("1 · Yangi mahsulot narxi eksportda mos keladi"):
        state, _, _ = smartup
        _, _, goods, _ = prepare(smartup)
        price = state.payload("price_type_uzb")["code"]
        item = {"inventory_code": goods["code"], "price_type": [{"price_type_code": price, "price": 12500}]}
        accepted(product_price_import(api, {"inventory": [item]}), code=goods["code"])
        verify_price(api, price, goods["id"], 12500)


case = method_case(
    run_product_price_import_save, "TMQ narxi / Import",
    "POS-01 · Yangi mahsulot narxi eksportda mos keladi",
    "https://api.greenwhite.uz/#/references/inventory-price-import",
)


@case
def test_92_product_price_import_save(api, smartup):
    run_product_price_import_save(api, smartup)
