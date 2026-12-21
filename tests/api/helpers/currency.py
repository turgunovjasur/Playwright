"""Filialning USD kurslarini o‘qish va vaqtinchalik yangilanishni qaytarish."""
from contextlib import closing, contextmanager
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sqlite3
from tempfile import gettempdir

from tests.api.core.client import APIError


VIEW = "anor/mk/currency_view"
DATE_FORMAT = "%d.%m.%Y"


@contextmanager
def currency_lock(state, *, refresh=False):
    """Local regression sessions may share the branch, a refresh needs exclusive access."""
    scope = "|".join((state["url"].rstrip("/"), str(state["company_code"]), str(state["filial_id"])))
    key = sha256(scope.encode()).hexdigest()
    path = Path(gettempdir()) / f"smartup-currency-{key}.lock"
    with closing(sqlite3.connect(path, timeout=0 if refresh else 60)) as connection:
        try:
            if refresh:
                connection.execute("BEGIN EXCLUSIVE")
            else:
                connection.execute("BEGIN")
                # A deferred transaction takes its shared lock at the first read.
                connection.execute("SELECT count(*) FROM sqlite_master").fetchone()
        except sqlite3.OperationalError as error:
            if error.sqlite_errorcode not in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                raise
            raise APIError("Filialda regression yoki kurs yangilanishi davom etmoqda") from error
        yield


def currency_rates(api, currency_id):
    rows = api.table(VIEW + ":currency_rates", ["rate_date", "rate"], data={"currency_id": currency_id})
    rates = {datetime.strptime(row["rate_date"], DATE_FORMAT).date(): Decimal(str(row["rate"])) for row in rows}
    if len(rates) != len(rows):
        raise APIError("Bir sanada bir nechta USD kursi topildi")
    return rates


def _rate_audits(api, currency_id):
    return api.table(VIEW + ":currency_rate_audits", ["t_audit_id", "t_user_id", "rate_date", "rate"],
                     data={"currency_id": currency_id})


def currency_snapshot(api, currency_id):
    audits = {row["t_audit_id"] for row in _rate_audits(api, currency_id)}
    before = currency_rates(api, currency_id)
    if before and not audits:
        raise APIError("Kurslar tarixi ko‘rinmayapti. Xavfsiz tiklash uchun yangilash boshlanmadi")
    return before, audits


def refresh_currency(api, currency_id):
    api.call(VIEW + ":update_currency_rate", api.context(currency_id=currency_id))


def restore_currency(api, currency_id, before, previous_audits, observed):
    """Smartup saves one rate for the bank's date, which can precede today."""
    current = currency_rates(api, currency_id)
    if current == before:
        return "Kurslar o‘zgarmadi"
    if observed is not None and current != observed:
        raise APIError("Tekshiruvdan keyin kurslar yana o‘zgardi. Tiklash to‘xtatildi")
    changes = [day for day in current if current[day] != before.get(day)]
    if len(changes) != 1 or before.keys() - current.keys():
        raise APIError("USD kurslaridagi o‘zgarishni bitta so‘rovga bog‘lab bo‘lmadi")
    day, = changes
    date = day.strftime(DATE_FORMAT)
    new = [row for row in _rate_audits(api, currency_id) if row["t_audit_id"] not in previous_audits]
    if (len(new) != 1 or not new[0]["t_audit_id"] or str(new[0]["t_user_id"]) != str(api.user_id)
            or new[0]["rate_date"] != date or Decimal(str(new[0]["rate"])) != current[day]):
        raise APIError(f"{date} dagi kursni test foydalanuvchisi yozgani tasdiqlanmadi. Tiklash to‘xtatildi")
    if day in before:
        api.call(VIEW + "$edit_rate", api.context(currency_id=currency_id, rate_date=date,
                                                  rate=format(before[day], "f")))
        result = f"{date} dagi avvalgi kurs tiklandi · {before[day]}"
    else:
        api.call(VIEW + "$delete_rate", api.context(currency_id=currency_id, rate_date=[date]))
        result = f"{date} uchun test qo‘shgan kurs o‘chirildi"
    if currency_rates(api, currency_id) != before:
        raise APIError(f"{date} dagi amal yakunida USD kurslari dastlabki holatga qaytmadi")
    return result
