"""Narx turi / Eksport · https://api.greenwhite.uz/#/references/price-type-export"""
import allure

from tests.api.core.public_client import check
from tests.api.methods.products import price_type_export
from ..checks import count_page, marks


pytestmark = marks("Narx turi / Eksport")


@allure.title("Narx turi / Eksport · Narx turlari sahifasida tanlangan ustunlar qaytadi")
def test_price_type_export(api):
    """1. Narx turlari sahifasida tanlangan ustunlar qaytadi."""
    with allure.step("1 · Narx turlari sahifasida tanlangan ustunlar qaytadi"):
        columns = ["code", "name", "state", "currency_code"]
        reply = price_type_export(api, {"column_list": columns, "limit": 1, "offset": 0})
        rows = count_page(reply, "data", 1, columns)
        check("Birinchi sahifa", len(rows), 1)
