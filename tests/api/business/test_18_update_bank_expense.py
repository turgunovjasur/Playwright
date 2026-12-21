"""API-18 · Bank chiqimi tahrirlanganda ikkita hujjat va 80 000 so‘m farq"""
from uuid import uuid4

import pytest

from tests.api.core.reporting import business_case
from tests.api.helpers.bank import bank_journal
from tests.api.helpers.finance import check_movements


pytestmark = pytest.mark.api_external


def run_bank(smartup):
    """1. Hisob va kontragent. 2. Kirim va chiqim. 3. Tahrir. 4. Manfiy summa."""
    ref = "QA" + uuid4().hex[:12]
    journal = bank_journal(smartup, ref)
    check_movements(smartup, journal, ref, received=100000, spent=30000, corrected=20000, invalid_amount=-1)


case = business_case(
    run_bank, "API-18 · Bank chiqimi tahrirlanganda ikkita hujjat va 80 000 so‘m farq",
)


@case
def test_18_update_bank_expense(smartup):
    run_bank(smartup)
