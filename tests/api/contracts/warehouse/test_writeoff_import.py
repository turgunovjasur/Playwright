"""Hisobdan chiqarish / Import · https://api.greenwhite.uz/#/documents-warehouse/write-off-import"""
import allure

from tests.api.core.public_client import accepted
from tests.api.business.inventory import check_stock_after_import
from tests.api.methods.warehouse import writeoff_import
from tests.api.business.warehouse_operations import writeoff_case
from ..checks import marks


pytestmark = marks("Hisobdan chiqarish / Import")


@allure.title("Hisobdan chiqarish / Import · Chiqim 2 donaga kamaytiradi")
def test_writeoff_import(api, smartup):
    """1. Chiqim 2 donaga kamaytiradi."""
    with allure.step("1 · Chiqim 2 donaga kamaytiradi"):
        data, goods, source = writeoff_case(smartup)
        accepted(writeoff_import(api, {"writeoff": [data]}))
        check_stock_after_import("Ombor", api, source, goods, (8, 8))
