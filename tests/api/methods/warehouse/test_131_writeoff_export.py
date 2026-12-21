"""Hisobdan chiqarish / Eksport"""
import allure
import pytest

from tests.api.core.endpoints import warehouse
from tests.api.core.endpoints.warehouse import writeoff_export
from tests.api.core.public_client import import_one, one, one_after_import
from tests.api.core.reporting import method_case
from tests.api.helpers.warehouse_operations import writeoff_case


pytestmark = pytest.mark.api_external


def run_writeoff_export(api, smartup):
    """1. Eksportdagi chiqim raqami va qatori."""
    with allure.step("1 · Eksportdagi chiqim raqami va qatori"):
        data, goods, source = writeoff_case(smartup)
        import_one(api, warehouse.writeoff_import, "writeoff", data)
        row = one_after_import(api, writeoff_export, "writeoff", {"external_id": data["external_id"]},
                               writeoff_number=data["writeoff_number"], status="P", warehouse_code=source["code"])
        one(row, "writeoff_items", product_code=goods["code"], quantity=2)


case = method_case(
    run_writeoff_export, "Hisobdan chiqarish / Eksport",
    "POS-01 · Eksportdagi chiqim raqami va qatori",
    "https://api.greenwhite.uz/#/documents-warehouse/write-off-export",
)


@case
def test_131_writeoff_export(api, smartup):
    run_writeoff_export(api, smartup)
