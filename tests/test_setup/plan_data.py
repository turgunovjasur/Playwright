"""Resolve the extra IDs required by modules that reuse the UI setup."""
import os
from contextlib import closing

import allure

from tests.api.helpers.license import read_licenses, members
from tests.api.core.client import APIError, positive_id, require_fields
from tests.api.core.state import SetupState
from tests.api.helpers.bank_account import read_qa_account
from tests.api.helpers.operators import staff_role
from tests.api.helpers.products import measure_id
from utils.data_store import data_file, load_data_file
from utils.helper_utils import setup_license_policy_disabled, verified_setup_company


INTEGRATIONS = {"api-business", "api-methods"}


def selected_modules():
    if os.environ.get("SMARTUP_PLAN_STAGE") != "setup":
        return set()
    return set(filter(None, os.environ["SMARTUP_PLAN_MODULES"].split(",")))


def _license_id(api, user_id):
    rows = read_licenses(api, ["A"])
    attached = [positive_id(row["license_id"]) for row in rows
                if row["license_name"] == "ERP users" and row["status"] == "A"
                and str(user_id) in members(api, row["license_id"])]
    if len(attached) != 1:
        raise APIError("UI Setup foydalanuvchisi uchun yagona faol ERP litsenziyasi topilmadi")
    return attached[0]


def prepare_module_data(code):
    modules = selected_modules()
    if not modules.intersection(INTEGRATIONS | {"orders", "purchases", "retry-orders"}):
        return
    data = load_data_file()
    company = os.environ["COMPANY_CODE"]
    if company == "1":
        company = verified_setup_company(data)
    require_fields(data, code=code, suite="ui_setup", company_code=company,
                   url=os.environ["COMPANY_URL"], filial_name=f"filial-pw{code}")
    # API contracts use string IDs. Leave the original UI code and suite unchanged.
    for key, value in data.items():
        if key.endswith("_id") or "_id_" in key:
            data[key] = positive_id(value)
    with closing(SetupState(data_file(), data)) as state:
        with allure.step("UI Setup foydalanuvchisi, filiali va katalog IDlarini tekshirish"):
            head = state.admin(head_filial=True)
            if not setup_license_policy_disabled(data):
                state.save_id("license_id", _license_id(head, state["user_id"]))
            person = head.model("anor/mr/person/legal_person_view", person_id=state["filial_id"])
            require_fields(person, code=state["legal_person_code"], name=state["legal_person_name"], state="A")
            state.save(legal_person_id=state["filial_id"])
            if modules.intersection(INTEGRATIONS):
                account, _ = read_qa_account(head, state["legal_person_id"], code, state["currency_id_uzb"])
                state.save_id("qa_bank_account_id", account)
            state.save_id("role_id", staff_role(state.admin())["role_id"])
            user = state.user()
            state.save_id("measure_id", measure_id(user))
            sector = user.one("anor/mr/sector_list:table", ["sector_id", "name", "code", "state"],
                              filters=["code", "=", f"c_s_pw{code}"])
            require_fields(sector, name=f"sector-pw{code}", state="A")
            state.save_id("sector_id", sector["sector_id"])
        if modules.intersection(INTEGRATIONS | {"orders"}):
            from tests.api.setup.test_25_interorg_receiver import run_interorg_receiver
            with allure.step("Filiallararo amallar uchun qabul qiluvchi filialni tayyorlash"):
                run_interorg_receiver(state)
