"""Ishlab chiqarishning boshlang'ich qoldig'i / Import"""
import allure
import pytest

from tests.api.core.endpoints.accounting import init_manufacture_balance_import
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import today


pytestmark = pytest.mark.api_external


def run_init_manufacture_balance_import(api, api_state, qa_code):
    """1. Mavjud bo‘lmagan omborga boshlang‘ich qoldiq yozilmaydi."""
    with allure.step("1 · Mavjud bo‘lmagan omborga boshlang‘ich qoldiq yozilmaydi"):
        payload = {"warehouse_id": -1, "balance_number": qa_code, "currency_id": int(api_state["currency_id_uzb"]),
                   "balance_date": today(), "markings": [qa_code]}
        api.expect_rejection(init_manufacture_balance_import, payload,
                             reason=r"warehouse|склад|marking|маркиров|no_data_found")


case = method_case(
    run_init_manufacture_balance_import, "Ishlab chiqarishning boshlang'ich qoldig'i / Import",
    "NEG-01 · Mavjud bo‘lmagan omborga boshlang‘ich qoldiq yozilmaydi",
    "https://api.greenwhite.uz/#/documents-manufacturing/init-manufacture-balance-import",
)


@case
def test_01_init_manufacture_balance_import(api, api_state, qa_code):
    run_init_manufacture_balance_import(api, api_state, qa_code)
