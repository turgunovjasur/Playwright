"""Qaytarish / Import · https://api.greenwhite.uz/#/documents-sale/return-import"""
import allure

from tests.api.client import positive_id
from ...client import accepted
from ...customer_returns import check_document
from ...methods.orders import return_import
from ..checks import marks


pytestmark = marks("Qaytarish / Import")


@allure.title("Qaytarish / Import · Bitta qaytarim qoralamasini yozish")
def test_return_import(api, qa_return):
    """1. Bitta qaytarim qoralamasini yozish."""
    with allure.step("1 · Bitta qaytarim qoralamasini yozish"):
        accepted(return_import(api, {"return": [qa_return]}))
        positive_id(check_document(api, qa_return))
