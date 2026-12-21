"""Qaytarish sababi / Import"""
import allure
import pytest

from tests.api.core.endpoints.partners import return_reason_import
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.catalog import reason_data


pytestmark = pytest.mark.api_external


def run_return_reason_import(api, qa_code):
    """1. Yangi qaytarish sababi qabul qilinadi."""
    with allure.step("1 · Yangi qaytarish sababi qabul qilinadi"):
        accepted(return_reason_import(api, {"return_reason": [reason_data(qa_code)]}), code=qa_code)


case = method_case(
    run_return_reason_import, "Qaytarish sababi / Import",
    "POS-01 · Yangi qaytarish sababi qabul qilinadi",
    "https://api.greenwhite.uz/#/references/return-reason-import",
)


@case
def test_71_return_reason_import(api, qa_code):
    run_return_reason_import(api, qa_code)
