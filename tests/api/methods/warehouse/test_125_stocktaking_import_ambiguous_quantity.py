"""Inventarizatsiya / Import"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import stocktaking_import
from tests.api.core.public_client import check
from tests.api.core.reporting import method_case
from tests.api.helpers.inventory import stock
from tests.api.helpers.stocktaking import stocktaking_case


pytestmark = pytest.mark.api_external


def run_stocktaking_import_ambiguous_quantity(api, smartup):
    """1. Sanoqda ikkita miqdor birga yuborilmaydi."""
    with allure.step("1 · Sanoqda ikkita miqdor birga yuborilmaydi"):
        data, product, warehouse = stocktaking_case(smartup)
        data["stocktaking_items"][0]["quantity"] = "1"
        api.expect_rejection(stocktaking_import, {"stocktaking": [data]}, reference=data["external_id"],
                             reason=r"количеств|кол-во|quantity|остаток|остатка")
        check("Qoldiq o‘zgarmadi", stock(api, warehouse, product), (10, 10))


case = method_case(
    run_stocktaking_import_ambiguous_quantity, "Inventarizatsiya / Import",
    "NEG-01 · Sanoqda ikkita miqdor birga yuborilmaydi",
    "https://api.greenwhite.uz/#/documents-warehouse/stocktaking-import",
)


@case
def test_125_stocktaking_import_ambiguous_quantity(api, smartup):
    run_stocktaking_import_ambiguous_quantity(api, smartup)
