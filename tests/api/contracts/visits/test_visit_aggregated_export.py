"""Tashrif / Agregatlangan eksport · https://api.greenwhite.uz/#/documents-sale/visit-aggregated-export"""
from datetime import timedelta

import allure

from tests.api.core import pending
from tests.api.core.public_client import check, now
from tests.api.methods.visits import visit_aggregated_export
from ..checks import marks


pytestmark = marks("Tashrif / Agregatlangan eksport")


@pending.visit_counts
@allure.title("Tashrif / Agregatlangan eksport · Filialdagi tashriflarning umumiy va yangi soni")
def test_visit_aggregated_export(api, api_state):
    """1. Ikki kunni alohida o‘qish. 2. Umumiy son va yaratilgan tashriflar yig‘indisini solishtirish."""
    def counts(first, last):
        body = {"from": first.strftime("%d/%m/%Y"), "to": last.strftime("%d/%m/%Y"),
                "filial_id": int(api_state["filial_id"])}
        reply = visit_aggregated_export(api, body)
        for field in ("visits", "new_visits"):
            check(f"{field} manfiy bo‘lmagan butun son", str(reply[field]).isdecimal(), True)
        return int(reply["visits"]), int(reply["new_visits"])

    with allure.step("1 · Toshkent vaqti bilan kecha va undan oldingi kunni alohida o‘qish"):
        last = now().date() - timedelta(days=1)
        first = last - timedelta(days=1)
        total_first, new_first = counts(first, first)
        total_last, new_last = counts(last, last)
    with allure.step("2 · Davr faqat yaratilgan tashriflar soniga ta’sir qilishini tekshirish"):
        total, created = counts(first, last)
        check("Filialdagi jami N/A tashriflar davrga bog‘liq emas", (total_first, total_last), (total, total))
        check("Ikki kunda yaratilgan tashriflar", created, new_first + new_last)
