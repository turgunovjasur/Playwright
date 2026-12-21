"""Hisobdan chiqarish / Import"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import writeoff_import
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.inventory import check_stock_after_import
from tests.api.helpers.warehouse_operations import writeoff_case


pytestmark = pytest.mark.api_external


def run_writeoff_import(api, smartup):
    """1. Chiqim 2 donaga kamaytiradi."""
    with allure.step("1 · Chiqim 2 donaga kamaytiradi"):
        data, goods, source = writeoff_case(smartup)
        accepted(writeoff_import(api, {"writeoff": [data]}))
        check_stock_after_import("Ombor", api, source, goods, (8, 8))


case = method_case(
    run_writeoff_import, "Hisobdan chiqarish / Import",
    "POS-01 · Chiqim 2 donaga kamaytiradi",
    "https://api.greenwhite.uz/#/documents-warehouse/write-off-import",
)


@case
def test_132_writeoff_import(api, smartup):
    run_writeoff_import(api, smartup)
