"""Smartup QA bank statements only. No external bank or payment provider is involved."""
from uuid import uuid4

import allure

from tests.api.core.client import positive_id
from tests.api.setup.bank_account import read_qa_account

from tests.api.core.public_client import check
from .finance import Journal, check_movements, counterparty, operation_reason


def prepare_account(state, setup):
    """Select only the dedicated QA account in the prepared branch."""
    expected = state.values.get("qa_bank_account_id")
    identity, number = read_qa_account(setup, positive_id(state["filial_id"]), state.code,
                                       state["currency_id_uzb"], legacy=expected is None)
    if expected is not None:
        check("Setupda yaratilgan QA bank hisobi", identity, positive_id(expected))
    return identity, number


def bank_journal(smartup, ref):
    state, _, setup = smartup
    with allure.step("1 · Filialning QA bank hisobi va yangi yuridik kontragent"):
        identity, code = prepare_account(state, setup)
        reason = operation_reason(state, setup, "6820")
        return Journal("bank", "Банковские выписки", identity, code, reason, "6820",
                          str(state["currency_id_uzb"]), counterparty(state, setup, ref))


def run_bank(smartup):
    ref = "QA" + uuid4().hex[:12]
    journal = bank_journal(smartup, ref)
    check_movements(smartup, journal, ref, received=100000, spent=30000, corrected=20000, invalid_amount=-1)
