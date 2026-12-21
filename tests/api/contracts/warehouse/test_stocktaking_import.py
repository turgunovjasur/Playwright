"""Inventarizatsiya / Import · https://api.greenwhite.uz/#/documents-warehouse/stocktaking-import"""
import allure

from tests.api.core.public_client import accepted, check
from tests.api.business.inventory import check_stock_after_import, stock
from tests.api.methods.warehouse import stocktaking_import
from tests.api.business.stocktaking import stocktaking_case
from ..checks import marks


pytestmark = marks("Inventarizatsiya / Import")


@allure.title("Inventarizatsiya / Import · Sanoqda ikkita miqdor birga yuborilmaydi")
def test_stocktaking_import_ambiguous_quantity(api, smartup):
    """1. Sanoqda ikkita miqdor birga yuborilmaydi."""
    with allure.step("1 · Sanoqda ikkita miqdor birga yuborilmaydi"):
        data, product, warehouse = stocktaking_case(smartup)
        data["stocktaking_items"][0]["quantity"] = "1"
        api.expect_rejection(stocktaking_import, {"stocktaking": [data]}, reference=data["external_id"],
                             reason=r"количеств|кол-во|quantity|остаток|остатка")
        check("Qoldiq o‘zgarmadi", stock(api, warehouse, product), (10, 10))


@allure.title("Inventarizatsiya / Import · Sanoq hujjati ombor qoldig‘ini 10 dan 9 ga tushiradi")
def test_stocktaking_import_shortage(api, smartup):
    """1. Sanoq hujjati ombor qoldig‘ini 10 dan 9 ga tushiradi."""
    with allure.step("1 · Sanoq hujjati ombor qoldig‘ini 10 dan 9 ga tushiradi"):
        data, product, warehouse = stocktaking_case(smartup)
        accepted(stocktaking_import(api, {"stocktaking": [data]}))
        check_stock_after_import("Sanoqdan keyin", api, warehouse, product, (9, 9))
