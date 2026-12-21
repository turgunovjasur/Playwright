"""Qaytarish sababi / Import · https://api.greenwhite.uz/#/references/return-reason-import"""
import allure

from tests.api.core.public_client import accepted
from tests.api.methods.partners import return_reason_import
from ..catalog import reason_data
from ..checks import marks


pytestmark = marks("Qaytarish sababi / Import")


@allure.title("Qaytarish sababi / Import · Yangi qaytarish sababi qabul qilinadi")
def test_return_reason_import(api, qa_code):
    """1. Yangi qaytarish sababi qabul qilinadi."""
    with allure.step("1 · Yangi qaytarish sababi qabul qilinadi"):
        accepted(return_reason_import(api, {"return_reason": [reason_data(qa_code)]}), code=qa_code)
