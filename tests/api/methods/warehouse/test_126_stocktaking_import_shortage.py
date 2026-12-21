"""Inventarizatsiya / Import"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import stocktaking_import
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.inventory import check_stock_after_import
from tests.api.helpers.stocktaking import stocktaking_case


pytestmark = pytest.mark.api_external


def run_stocktaking_import_shortage(api, smartup):
    """1. Sanoq hujjati ombor qoldig‘ini 10 dan 9 ga tushiradi."""
    with allure.step("1 · Sanoq hujjati ombor qoldig‘ini 10 dan 9 ga tushiradi"):
        data, product, warehouse = stocktaking_case(smartup)
        accepted(stocktaking_import(api, {"stocktaking": [data]}))
        check_stock_after_import("Sanoqdan keyin", api, warehouse, product, (9, 9))


case = method_case(
    run_stocktaking_import_shortage, "Inventarizatsiya / Import",
    "POS-01 · Sanoq hujjati ombor qoldig‘ini 10 dan 9 ga tushiradi",
    "https://api.greenwhite.uz/#/documents-warehouse/stocktaking-import",
)


@case
def test_126_stocktaking_import_shortage(api, smartup):
    run_stocktaking_import_shortage(api, smartup)
