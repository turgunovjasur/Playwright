"""Ishlab chiqarishning boshlang'ich qoldig'i / Import"""
import allure
import pytest

from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints.accounting import init_manufacture_balance_import
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import today


pytestmark = pytest.mark.api_external


def run_init_manufacture_balance_import_draft(api, api_state, qa_code, smartup):
    """1. Ishlab chiqarish qoralamasi o‘sha ID bilan yangilanadi."""
    with allure.step("1 · Ishlab chiqarish qoralamasi o‘sha ID bilan yangilanadi"):
        item = {"warehouse_id": int(api_state["warehouse_id"]), "balance_number": qa_code,
                "currency_id": int(api_state["currency_id_uzb"]), "balance_date": today(),
                "markings": ["010478000000000121" + qa_code]}
        identity = positive_id(accepted(init_manufacture_balance_import(api, item))["code"])
        item.update(balance_id=identity, markings=["010478000000000121" + qa_code + "B"])
        accepted(init_manufacture_balance_import(api, item), code=identity)
        table = "anor/mfg/manufacture/init_manufacture_balance_list:table"
        row = smartup[2].one(table, ["balance_id", "posted"], filters=["balance_number", "=", qa_code])
        require_fields(row, balance_id=identity, posted="N")


case = method_case(
    run_init_manufacture_balance_import_draft, "Ishlab chiqarishning boshlang'ich qoldig'i / Import",
    "POS-01 · Ishlab chiqarish qoralamasi o‘sha ID bilan yangilanadi",
    "https://api.greenwhite.uz/#/documents-manufacturing/init-manufacture-balance-import",
)


@case
def test_02_init_manufacture_balance_import_draft(api, api_state, qa_code, smartup):
    run_init_manufacture_balance_import_draft(api, api_state, qa_code, smartup)
