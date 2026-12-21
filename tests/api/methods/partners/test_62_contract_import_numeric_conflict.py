"""Shartnoma / Import"""
from uuid import uuid4

import allure
import pytest

from tests.api.core.public_client import check, now
from tests.api.core.reporting import method_case
from tests.api.helpers.order_contracts import contract_data, save_contract, verify_conflict


pytestmark = pytest.mark.api_external


def run_contract_import_numeric_conflict(smartup, qa_code):
    """1. Ikki sonli tashqi ID. 2. Zid ID lar. 3. Ikkala shartnoma o‘zgarmagan."""
    state, api, setup = smartup
    with allure.step("1 · Bitta mijozga sonlardan iborat ikki xil tashqi ID bilan shartnoma saqlash"):
        client = "C" + qa_code
        state.send(setup, "natural_client", first_name=client, code=client)
        start = now().date()
        first = contract_data(qa_code + "A", client, start, 30)
        second = contract_data(qa_code + "B", client, start, 60)
        for item in (first, second):
            item["external_id"] = str(uuid4().int % 10**17 + 10**17)
        ids = save_contract(api, first), save_contract(api, second)
        check("Shartnomalar alohida saqlandi", ids[0] != ids[1], True)
    with allure.step("2 · Zid ID larni rad etish va ikkala shartnomani qayta tekshirish"):
        verify_conflict(api, first, second, ids)


case = method_case(
    run_contract_import_numeric_conflict, "Shartnoma / Import",
    "NEG-02 · Ikki shartnomaning sonli ID lari aralashtirilsa amal rad etiladi",
    "https://api.greenwhite.uz/#/references/contract-import",
)


@case
def test_62_contract_import_numeric_conflict(smartup, qa_code):
    run_contract_import_numeric_conflict(smartup, qa_code)
