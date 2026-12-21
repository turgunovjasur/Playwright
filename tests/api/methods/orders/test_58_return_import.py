"""Qaytarish / Import"""
import allure
import pytest

from tests.api.core.client import positive_id
from tests.api.core.endpoints.orders import return_import
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.customer_returns import check_document


pytestmark = pytest.mark.api_external


def run_return_import(api, qa_return):
    """1. Bitta qaytarim qoralamasini yozish."""
    with allure.step("1 · Bitta qaytarim qoralamasini yozish"):
        accepted(return_import(api, {"return": [qa_return]}))
        positive_id(check_document(api, qa_return))


case = method_case(
    run_return_import, "Qaytarish / Import",
    "POS-01 · Bitta qaytarim qoralamasini yozish",
    "https://api.greenwhite.uz/#/documents-sale/return-import",
)


@case
def test_58_return_import(api, qa_return):
    run_return_import(api, qa_return)
