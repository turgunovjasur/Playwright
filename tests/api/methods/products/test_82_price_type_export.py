"""Narx turi / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.products import price_type_export
from tests.api.core.public_client import check
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import count_page


pytestmark = pytest.mark.api_external


def run_price_type_export(api):
    """1. Narx turlari sahifasida tanlangan ustunlar qaytadi."""
    with allure.step("1 · Narx turlari sahifasida tanlangan ustunlar qaytadi"):
        columns = ["code", "name", "state", "currency_code"]
        reply = price_type_export(api, {"column_list": columns, "limit": 1, "offset": 0})
        rows = count_page(reply, "data", 1, columns)
        check("Birinchi sahifa", len(rows), 1)


case = method_case(
    run_price_type_export, "Narx turi / Eksport",
    "POS-01 · Narx turlari sahifasida tanlangan ustunlar qaytadi",
    "https://api.greenwhite.uz/#/references/price-type-export",
)


@case
def test_82_price_type_export(api):
    run_price_type_export(api)
