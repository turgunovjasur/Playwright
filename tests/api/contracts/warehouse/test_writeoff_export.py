"""Hisobdan chiqarish / Eksport · https://api.greenwhite.uz/#/documents-warehouse/write-off-export"""
import allure

from tests.api.core.public_client import import_one, one, one_after_import
from tests.api.methods import warehouse
from tests.api.methods.warehouse import writeoff_export
from tests.api.business.warehouse_operations import writeoff_case
from ..checks import marks


pytestmark = marks("Hisobdan chiqarish / Eksport")


@allure.title("Hisobdan chiqarish / Eksport · Eksportdagi chiqim raqami va qatori")
def test_writeoff_export(api, smartup):
    """1. Eksportdagi chiqim raqami va qatori."""
    with allure.step("1 · Eksportdagi chiqim raqami va qatori"):
        data, goods, source = writeoff_case(smartup)
        import_one(api, warehouse.writeoff_import, "writeoff", data)
        row = one_after_import(api, writeoff_export, "writeoff", {"external_id": data["external_id"]},
                               writeoff_number=data["writeoff_number"], status="P", warehouse_code=source["code"])
        one(row, "writeoff_items", product_code=goods["code"], quantity=2)
