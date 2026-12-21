"""Yetkazib beruvchiga qaytarish / Import"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import supplier_return_import
from tests.api.core.public_client import accepted, check
from tests.api.core.reporting import method_case
from tests.api.helpers.inventory import stock


pytestmark = pytest.mark.api_external


def run_supplier_return_import(api, qa_supplier_return):
    """1. Yetkazib beruvchiga qaytarish qoralamasi."""
    with allure.step("1 · Yetkazib beruvchiga qaytarish qoralamasi"):
        prepared, data = qa_supplier_return
        accepted(supplier_return_import(api, {"return": [data]}))
        check("Qoldiq", stock(api, prepared[3], prepared[2]), (10, 10))


case = method_case(
    run_supplier_return_import, "Yetkazib beruvchiga qaytarish / Import",
    "POS-01 · Yetkazib beruvchiga qaytarish qoralamasi",
    "https://api.greenwhite.uz/#/documents-warehouse/return-to-suppliers-import",
)


@case
def test_128_supplier_return_import(api, qa_supplier_return):
    run_supplier_return_import(api, qa_supplier_return)
