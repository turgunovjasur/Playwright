"""Qaytarish sababi / Eksport"""
import allure
import pytest

from tests.api.core.client import positive_id
from tests.api.core.endpoints import partners
from tests.api.core.endpoints.partners import return_reason_export
from tests.api.core.public_client import accepted, one
from tests.api.core.reporting import method_case
from tests.api.helpers.catalog import reason_data


pytestmark = pytest.mark.api_external


def run_return_reason_export(api, qa_code):
    """1. Qaytarish sababi kodi va nomi mos."""
    with allure.step("1 · Qaytarish sababi kodi va nomi mos"):
        item = reason_data(qa_code)
        accepted(partners.return_reason_import(api, {"return_reason": [item]}), code=qa_code)
        with api.export_session() as session:
            row = one(return_reason_export(session, {"code": qa_code}), "return_reason", **item)
        positive_id(row["return_reason_id"])


case = method_case(
    run_return_reason_export, "Qaytarish sababi / Eksport",
    "POS-01 · Qaytarish sababi kodi va nomi mos",
    "https://api.greenwhite.uz/#/references/return-reason-export",
    allure.tag("Devga yuborilgan"),
)


@case
def test_70_return_reason_export(api, qa_code):
    run_return_reason_export(api, qa_code)
