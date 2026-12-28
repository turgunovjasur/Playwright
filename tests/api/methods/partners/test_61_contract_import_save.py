"""Shartnoma / Import"""
import allure
import pytest

from tests.api.core.client import positive_id
from tests.api.core.endpoints import partners
from tests.api.core.endpoints.partners import contract_import
from tests.api.core.public_client import accepted, one, read_after_import, records
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import today


pytestmark = pytest.mark.api_external


def run_contract_import_save(api, smartup, qa_code):
    """1. Yangi mijozga shartnoma yoziladi va kod bilan topiladi."""
    with allure.step("1 · Yangi mijozga shartnoma yoziladi va kod bilan topiladi"):
        state, _, setup = smartup
        client = "C" + qa_code
        state.send(setup, "natural_client", first_name=client, code=client)
        item = {"code": qa_code, "external_id": qa_code, "contract_number": qa_code, "contract_date": today(),
                "person_code": client, "currency_code": "860", "state": "A", "name": qa_code}
        accepted(contract_import(api, {"contract": [item]}), code=qa_code)

        # Until the new contract is visible, the external ID filter can return unrelated rows.
        # The export omits external_id. Wait for the code, then check the entire response.
        reply = read_after_import(
            lambda: partners.contract_export(api, {"external_id": qa_code}),
            lambda data: any(row["code"] == qa_code for row in records(data, "contract", ("code",))),
        )
        row = one(reply, "contract", code=qa_code, contract_number=qa_code, person_code=client, currency_code="860")
        positive_id(row["contract_id"])


case = method_case(
    run_contract_import_save, "Shartnoma / Import",
    "POS-01 · Yangi mijozga shartnoma yoziladi va kod bilan topiladi",
    "https://api.greenwhite.uz/#/references/contract-import",
)


@case
def test_61_contract_import_save(api, smartup, qa_code):
    run_contract_import_save(api, smartup, qa_code)
