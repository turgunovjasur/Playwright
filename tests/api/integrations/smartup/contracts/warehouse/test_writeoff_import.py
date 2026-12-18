"""Hisobdan chiqarish / Import · https://api.greenwhite.uz/#/documents-warehouse/write-off-import"""
import allure

from ...client import accepted, check
from ...inventory import stock
from ...methods.warehouse import writeoff_import
from ...warehouse_operations import writeoff_case
from ..checks import marks


pytestmark = marks("Hisobdan chiqarish / Import")


@allure.title("Hisobdan chiqarish / Import · Chiqim 2 donaga kamaytiradi")
def test_writeoff_import(api, smartup):
    """1. Chiqim 2 donaga kamaytiradi."""
    with allure.step("1 · Chiqim 2 donaga kamaytiradi"):
        data, goods, source = writeoff_case(smartup)
        accepted(writeoff_import(api, {"writeoff": [data]}))
        check("Ombor", stock(api, source, goods), (8, 8))
