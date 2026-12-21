"""Shartnoma / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.partners import contract_export
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import dated_rows, today_filter


pytestmark = pytest.mark.api_external


def run_contract_export(api):
    """1. Shartnomalar berilgan sanadan tashqariga chiqmaydi."""
    with allure.step("1 · Shartnomalar berilgan sanadan tashqariga chiqmaydi"):
        dates = today_filter("contract_date")
        reply = contract_export(api, dates)
        dated_rows(reply, "contract", "contract_id", "contract_date", dates["begin_contract_date"])


case = method_case(
    run_contract_export, "Shartnoma / Eksport",
    "POS-01 · Shartnomalar berilgan sanadan tashqariga chiqmaydi",
    "https://api.greenwhite.uz/#/references/contract-export",
)


@case
def test_59_contract_export(api):
    run_contract_export(api)
