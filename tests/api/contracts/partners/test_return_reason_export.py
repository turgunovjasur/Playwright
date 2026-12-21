"""Qaytarish sababi / Eksport · https://api.greenwhite.uz/#/references/return-reason-export"""
import allure

from tests.api.core.client import positive_id
from tests.api.core.public_client import accepted, one
from tests.api.methods import partners
from tests.api.methods.partners import return_reason_export
from ..catalog import reason_data
from ..checks import marks


pytestmark = marks("Qaytarish sababi / Eksport")


@allure.title("Qaytarish sababi / Eksport · Qaytarish sababi kodi va nomi mos")
def test_return_reason_export(api, qa_code):
    """1. Qaytarish sababi kodi va nomi mos."""
    with allure.step("1 · Qaytarish sababi kodi va nomi mos"):
        item = reason_data(qa_code)
        accepted(partners.return_reason_import(api, {"return_reason": [item]}), code=qa_code)
        with api.export_session() as session:
            row = one(return_reason_export(session, {"code": qa_code}), "return_reason", **item)
        positive_id(row["return_reason_id"])
