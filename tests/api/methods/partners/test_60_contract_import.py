"""Shartnoma / Import"""
import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints.partners import contract_import
from tests.api.core.public_client import check
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import today


pytestmark = pytest.mark.api_external


def run_contract_import(api, qa_code):
    """1. Noma’lum kontragentga shartnoma ochilmaydi."""
    with allure.step("1 · Noma’lum kontragentga shartnoma ochilmaydi"):
        item = {"code": qa_code, "external_id": qa_code, "contract_number": qa_code, "contract_date": today(),
                "person_code": qa_code, "currency_code": "860", "state": "A", "name": qa_code}
        reply = contract_import(api, {"contract": [item]}, expected_status=400)
        require_fields(reply, error_code="A02-24-008")
        check("Rad etilgan mijoz", qa_code in reply["message"], True)
        check("Saqlangan shartnomalar", reply.get("successes", []), [])


case = method_case(
    run_contract_import, "Shartnoma / Import",
    "NEG-01 · Noma’lum kontragentga shartnoma ochilmaydi",
    "https://api.greenwhite.uz/#/references/contract-import",
)


@case
def test_60_contract_import(api, qa_code):
    run_contract_import(api, qa_code)
