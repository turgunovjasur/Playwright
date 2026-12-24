"""API equivalent of UI setup step 01: Legal Person."""

import allure
import pytest
from faker import Faker

from tests.api.core.client import APIError, require_fields
from tests.api.core.qa_environment import qa_environment
from tests.api.core.setup_reporting import api_setup_case
from tests.api.helpers.bank_account import new_qa_account, read_qa_account
from tests.api.helpers.branches import legal_person_types


pytestmark = pytest.mark.api_setup


def run_legal_person(api_setup, *, include_bank=True):
    """1 - Login as company admin and load legal-person defaults
    2 - Create the setup legal person
    3 - Read back name, code, active state and the requested QA account
    """
    s = api_setup
    legal_name = f"{Faker('ru_RU').company()} legal_person-pw{s.code}"
    legal_code = s.payload("legal_person")["code"]
    with allure.step("1 - Login as company admin and load legal-person defaults"):
        api = s.admin(head_filial=True)
        person_types = legal_person_types(api)
    with allure.step("2 - Create the setup legal person"):
        if s.values.get("legal_person_id"):
            raise APIError(
                "Bu setup uchun yuridik shaxs IDsi avval saqlangan. "
                "Yakka yaratish qadamini yangi kod bilan bajarish uchun run_config.toml ichida execution.new_code=1 qo‘ying."
            )
        account = None
        if include_bank and qa_environment(s) is not None:
            account = new_qa_account(api, s.code)
        result = s.send(api, "legal_person", name=legal_name,
                        person_types=person_types,
                        bank_accounts=[account] if account else [])
        s.save_id("legal_person_id", result["person_id"])
    with allure.step("3 - Read back name, code and active state"):
        view = api.model("anor/mr/person/legal_person_view", person_id=s["legal_person_id"])
        require_fields(view, name=legal_name, code=legal_code, state="A")
        s.save(legal_person_code=legal_code, legal_person_name=view["name"])
        if account:
            with allure.step("QA filialining so‘mdagi bank hisobini qayta o‘qish"):
                identity, _ = read_qa_account(api, s["legal_person_id"], s.code, account["currency_id"])
                s.save(qa_bank_account_id=identity, currency_id_uzb=account["currency_id"])


@api_setup_case
def test_01_legal_person(api_setup):
    run_legal_person(api_setup)
