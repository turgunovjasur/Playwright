"""Shartnoma / Eksport · https://api.greenwhite.uz/#/references/contract-export"""
import allure

from tests.api.methods.partners import contract_export
from ..checks import dated_rows, marks, today_filter


pytestmark = marks("Shartnoma / Eksport")


@allure.title("Shartnoma / Eksport · Shartnomalar berilgan sanadan tashqariga chiqmaydi")
def test_contract_export(api):
    """1. Shartnomalar berilgan sanadan tashqariga chiqmaydi."""
    with allure.step("1 · Shartnomalar berilgan sanadan tashqariga chiqmaydi"):
        dates = today_filter("contract_date")
        reply = contract_export(api, dates)
        dated_rows(reply, "contract", "contract_id", "contract_date", dates["begin_contract_date"])
