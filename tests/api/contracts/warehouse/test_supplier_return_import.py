"""Yetkazib beruvchiga qaytarish / Import · https://api.greenwhite.uz/#/documents-warehouse/return-to-suppliers-import"""
import allure

from tests.api.core.public_client import accepted, check
from tests.api.business.inventory import stock
from tests.api.methods.warehouse import supplier_return_import
from ..checks import marks


pytestmark = marks("Yetkazib beruvchiga qaytarish / Import")


@allure.title("Yetkazib beruvchiga qaytarish / Import · Yetkazib beruvchiga qaytarish qoralamasi")
def test_supplier_return_import(api, qa_supplier_return):
    """1. Yetkazib beruvchiga qaytarish qoralamasi."""
    with allure.step("1 · Yetkazib beruvchiga qaytarish qoralamasi"):
        prepared, data = qa_supplier_return
        accepted(supplier_return_import(api, {"return": [data]}))
        check("Qoldiq", stock(api, prepared[3], prepared[2]), (10, 10))
