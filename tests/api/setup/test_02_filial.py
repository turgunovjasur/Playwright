"""API equivalent of UI setup step 02: Filial."""

import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.helpers.bank_account import currency_id
from tests.api.core.setup_reporting import api_setup_case


pytestmark = pytest.mark.api_setup


def run_filial(api_setup):
    """1 - Resolve UZS and USD currency IDs from this company
    2 - Create the filial linked to the legal person
    3 - Verify the filial and legal-person link
    """
    s = api_setup
    with allure.step("1 - Resolve UZS and USD currency IDs from this company"):
        api = s.admin(head_filial=True)
        if not s.values.get("currency_id_uzb"):
            s.save_id("currency_id_uzb", currency_id(api, "860"))
        s.save_id("currency_id", currency_id(api, "840"))
    with allure.step("2 - Create the filial linked to the legal person"):
        result = s.send(api, "filial")
        s.save_id("filial_id", result["filial_id"])
    with allure.step("3 - Verify the filial and legal-person link"):
        view = api.model("anor/mr/filial_view", filial_id=s["filial_id"])
        require_fields(view, name=f"filial-pw{s.code}", legal_person_code=s["legal_person_code"], base_currency_name="Узбекский сум", state="A")
        s.save(filial_name=view["name"], filial_legal_person_code=s["legal_person_code"], filial_currency="Узбекский сум")


@api_setup_case
def test_02_filial(api_setup):
    run_filial(api_setup)
