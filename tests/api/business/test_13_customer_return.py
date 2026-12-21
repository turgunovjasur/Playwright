"""API-13 · To‘langan va qarzli sotuvdan bittadan tovar qaytarish"""
import allure
import pytest

from tests.api.core.endpoints import orders
from tests.api.core.public_client import check, evidence, import_one
from tests.api.core.reporting import business_case
from tests.api.helpers.customer_returns import check_document, check_return_balance, return_data, return_reason
from tests.api.helpers.payments import archived_order
from tests.api.helpers.reservations import stocked_sale
from tests.api.helpers.sale import ledger, pay


pytestmark = pytest.mark.api_external


def run_customer_return(smartup):
    """1–3. Kirim. 4. Sotuv. 5. Qoralama. 6. Arxiv. 7. Yaroqsiz sabab."""
    _, external, setup = smartup
    reason = return_reason(setup)
    for paid in (True, False):
        with allure.step("To‘langan sotuv" if paid else "Ochiq qarzli sotuv"):
            prepared, sale = stocked_sale(smartup)
            reference = prepared[0]
            with allure.step("4 · 4 dona sotish va mijoz hisobini tekshirish"):
                order = archived_order(external, prepared, sale, reference, 4)
                ledger(external, sale["client"], 28000, 0)
                if paid:
                    pay(smartup, prepared, sale, order)
                debt = 0 if paid else 28000
            number = reference + "R"
            data = return_data(prepared, sale, order, reason, number)
            with allure.step("5 · Bir dona qoralama qaytarim ombor va qarzni o‘zgartirmaydi"):
                import_one(external, orders.return_import, "return", data)
                identity = check_document(external, data)
                evidence("Qoralama", order=order, returned=identity, paid=paid, reason=reason)
                check_return_balance(external, sale["client"], prepared, order, debt, 0)
            with allure.step("6 · O‘sha qaytarimni arxivlash va sof qarzdagi 7 000 so‘m farqni tekshirish"):
                data.update(deal_id=identity, status="A")
                import_one(external, orders.return_import, "return", data)
                check("Qaytarim ID", check_document(external, data), identity)
                check_return_balance(external, sale["client"], prepared, order, debt, 7000)
            with allure.step("7 · Noma’lum sabab bilan boshqa qaytarim saqlanmaydi"):
                bad = return_data(prepared, sale, order, "BAD" + reference, number + "X")
                external.expect_rejection(orders.return_import, {"return": [bad]}, reference=bad["external_id"],
                                          reason=r"причин.*возврат|return reason")
                saved = check_document(external, data)
                check("Dastlabki qaytarim o‘zgarmadi", saved, identity)
                invalid = external.rows(orders.return_export, "return", {"external_id": bad["external_id"]})
                check("Rad etilgan qaytarim", [r for r in invalid if r.get("external_id") == bad["external_id"]], [])
                check_return_balance(external, sale["client"], prepared, order, debt, 7000)


case = business_case(
    run_customer_return, "API-13 · To‘langan va qarzli sotuvdan bittadan tovar qaytarish",
)


@case
def test_13_customer_return(smartup):
    run_customer_return(smartup)
