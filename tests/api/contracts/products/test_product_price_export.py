"""TMQ narxi / Eksport · https://api.greenwhite.uz/#/references/inventory-price-export"""
import allure

from tests.api.core.public_client import check
from tests.api.methods.products import product_price_export
from ..checks import marks, product_prices


pytestmark = marks("TMQ narxi / Eksport")


@allure.title("TMQ narxi / Eksport · So‘mdagi narx turi va 7 000 so‘mlik katalog narxi")
def test_product_price_export(api, api_state):
    """1. So‘mdagi narx turi va 7 000 so‘mlik katalog narxi."""
    with allure.step("1 · So‘mdagi narx turi va 7 000 so‘mlik katalog narxi"):
        code = api_state.payload("price_type_uzb")["code"]
        reply = product_price_export(api, {"price_type_codes": [code]})
        check("Mahsulot narxi", product_prices(reply, code, api_state["product_id"]), [7000])
