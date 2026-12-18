"""Inventarizatsiya / Eksport · https://api.greenwhite.uz/#/documents-warehouse/stocktaking-export"""
from decimal import Decimal

import allure

from ...client import check, import_one, one
from ...methods import warehouse
from ...methods.warehouse import stocktaking_export
from ...stocktaking import stocktaking_case
from ..checks import marks


pytestmark = marks("Inventarizatsiya / Eksport")


@allure.title("Inventarizatsiya / Eksport · Sanoq qoldiqdan bir dona farqni ko‘rsatadi")
def test_stocktaking_export(api, smartup):
    """1. Sanoq qoldiqdan bir dona farqni ko‘rsatadi."""
    with allure.step("1 · Sanoq qoldiqdan bir dona farqni ko‘rsatadi"):
        data, product, _ = stocktaking_case(smartup)
        import_one(api, warehouse.stocktaking_import, "stocktaking", data)
        row = one(stocktaking_export(api, {"external_id": data["external_id"]}), "stocktaking", status="P")
        item = one(row, "stocktaking_items", product_code=product["code"])
        check("Sanoq farqi", Decimal(item["quantity"]), -1)
