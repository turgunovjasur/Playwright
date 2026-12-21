"""API-17 · Kassada chiqimni yangilashda balans 14 000 dan 12 000 ga o‘zgaradi"""
from uuid import uuid4

import pytest

from tests.api.core.reporting import business_case
from tests.api.helpers.finance import cash_journal, check_movements


pytestmark = pytest.mark.api_external


def run_cash(smartup):
    """1. Kassa. 2. Kirim va chiqim. 3. Tahrir. 4. Nol summa."""
    ref = "QA" + uuid4().hex[:12]
    journal = cash_journal(smartup, ref)
    check_movements(smartup, journal, ref, received=20000, spent=6000, corrected=8000, invalid_amount=0)


case = business_case(
    run_cash, "API-17 · Kassada chiqimni yangilashda balans 14 000 dan 12 000 ga o‘zgaradi",
)


@case
def test_17_update_cash_expense(smartup):
    run_cash(smartup)
