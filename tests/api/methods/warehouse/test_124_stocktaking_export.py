"""Inventarizatsiya / Eksport"""
from decimal import Decimal

import allure
import pytest

from tests.api.core.endpoints import warehouse
from tests.api.core.endpoints.warehouse import stocktaking_export
from tests.api.core.public_client import check, import_one, one, one_after_import
from tests.api.core.reporting import method_case
from tests.api.helpers.stocktaking import stocktaking_case


pytestmark = pytest.mark.api_external


def run_stocktaking_export(api, smartup):
    """1. Sanoq qoldiqdan bir dona farqni ko‘rsatadi."""
    with allure.step("1 · Sanoq qoldiqdan bir dona farqni ko‘rsatadi"):
        data, product, _ = stocktaking_case(smartup)
        import_one(api, warehouse.stocktaking_import, "stocktaking", data)
        row = one_after_import(api, stocktaking_export, "stocktaking", {"external_id": data["external_id"]},
                               stocktaking_number=data["stocktaking_number"], warehouse_code=data["warehouse_code"],
                               status="P")
        item = one(row, "stocktaking_items", product_code=product["code"])
        check("Sanoq farqi", Decimal(item["quantity"]), -1)


case = method_case(
    run_stocktaking_export, "Inventarizatsiya / Eksport",
    "POS-01 · Sanoq qoldiqdan bir dona farqni ko‘rsatadi",
    "https://api.greenwhite.uz/#/documents-warehouse/stocktaking-export",
)


@case
def test_124_stocktaking_export(api, smartup):
    run_stocktaking_export(api, smartup)
