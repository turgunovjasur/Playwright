"""API-53 · Markaziy bankdan USD kursini yangilash va avvalgi holatni tiklash."""
import allure
import pytest

from tests.api.core.client import APIError
from tests.api.core.public_client import check, evidence
from tests.api.core.reporting import business_case
from tests.api.helpers.currency import (
    currency_lock, currency_rates, currency_snapshot, refresh_currency, restore_currency,
)


pytestmark = pytest.mark.api_external


def run_currency_refresh(api_state):
    """1. Filialning USD kurslarini saqlab olish.
    2. Markaziy bankdan USD kursini yangilash.
    3. Eng yangi va o‘zgargan kurslar musbatligini tekshirish.
    4. Test qo‘shgan kursni o‘chirish yoki avvalgi qiymatni tiklash va tekshirish.
    """
    with currency_lock(api_state, refresh=True):
        with allure.step("1 · Avvalgi USD kurslari va o‘zgarishlar tarixini o‘qish"):
            api = api_state.user()
            currency_id = api_state["currency_id"]
            before, audits = currency_snapshot(api, currency_id)
        observed = None
        try:
            with allure.step("2 · Markaziy bankdan USD kursini yangilash"):
                refresh_currency(api, currency_id)
            with allure.step("3 · Eng yangi va o‘zgargan USD kurslarini tekshirish"):
                observed = currency_rates(api, currency_id)
                if not observed:
                    raise APIError("Kurs yangilanganidan keyin saqlangan kurslar ro‘yxati bo‘sh")
                changed = {day for day, rate in observed.items() if rate != before.get(day)}
                for day in sorted(changed | {max(observed)}):
                    rate = observed[day]
                    evidence("Saqlangan USD kursi", date=day, before=before.get(day), rate=rate)
                    check(f"{day} dagi USD kursi musbat", rate.is_finite() and rate > 0, True)
        finally:
            with allure.step("4 · USD kurslarini avvalgi holatiga qaytarish va tekshirish"):
                result = restore_currency(api, currency_id, before, audits, observed)
                evidence("Kurslarni tiklash", result=result)


case = business_case(
    run_currency_refresh, "API-53 · Markaziy bankdan USD kursini yangilash va avvalgi holatni tiklash",
)


@case
def test_53_currency_refresh(api_state):
    run_currency_refresh(api_state)
