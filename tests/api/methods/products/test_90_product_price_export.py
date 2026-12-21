"""TMQ narxi / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.products import product_price_export
from tests.api.core.public_client import check
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import product_prices


pytestmark = pytest.mark.api_external


def run_product_price_export(api, api_state):
    """1. So‘mdagi narx turi va 7 000 so‘mlik katalog narxi."""
    with allure.step("1 · So‘mdagi narx turi va 7 000 so‘mlik katalog narxi"):
        code = api_state.payload("price_type_uzb")["code"]
        reply = product_price_export(api, {"price_type_codes": [code]})
        check("Mahsulot narxi", product_prices(reply, code, api_state["product_id"]), [7000])


case = method_case(
    run_product_price_export, "TMQ narxi / Eksport",
    "POS-01 · So‘mdagi narx turi va 7 000 so‘mlik katalog narxi",
    "https://api.greenwhite.uz/#/references/inventory-price-export",
)


@case
def test_90_product_price_export(api, api_state):
    run_product_price_export(api, api_state)
