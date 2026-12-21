"""API-03 · Xarid, kirim, sotuv va ikki to‘lov orqali qarzni yopish"""
import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints import finance as finance_api
from tests.api.core.public_client import check, evidence, exported
from tests.api.core.reporting import business_case
from tests.api.helpers.inventory import balances, quantity, stock
from tests.api.helpers.receipts import prepare, receive_purchase
from tests.api.helpers.sale import change_status, draft, ledger, pay, prepare_sale, verify_order


pytestmark = pytest.mark.api_external


def sell(external, prepared, sale):
    _, _, product, warehouse = prepared
    with allure.step("4 · 4 × 7 000 so‘mlik qoralamani import qilish"):
        ledger(external, sale["client"], 0, 0)
        order_id = draft(external, prepared, sale)
        evidence("Buyurtma", id=order_id, total=28000)
    states = [("D", 10, 10), ("B#N", 10, 6), ("B#E", 10, 6), ("B#W", 10, 6),
              ("B#S", 6, 6), ("B#V", 6, 6), ("A", 6, 6)]
    for status, total, free in states:
        with allure.step(f"5 · {status} holati, mahsulot qoldig‘i va qarz"):
            if status != "D":
                change_status(external, order_id, status)
            verify_order(external, prepared, sale, order_id, status)
            check(f"{status} jami va erkin qoldiq", stock(external, warehouse, product), (total, free))
            transit = 4 if status in ("B#S", "B#V") else 0
            if status in ("B#S", "B#V", "A"):
                rows = balances(external, warehouse, conditions=["T"])
                check("Yo‘ldagi tovar", quantity(rows, warehouse, product), transit)
            debt = 28000 if status == "A" else 0
            ledger(external, sale["client"], debt, 0)
            evidence("Status tasdiqlandi", status=status, total=total, reserved=total-free,
                     free=free, transit=transit, debt=debt)
    return order_id


def run_sale(smartup):
    """1. Muhit. 2. Xarid. 3. Kirim. 4–5. Sotuv. 6. To‘lovlar. 7. To‘lov va qoldiq."""
    _, external, _ = smartup
    with allure.step("1 · Noyob tovar, yetkazib beruvchi, sotuv narxi va mijoz"):
        prepared = prepare(smartup)
        sale = prepare_sale(smartup, prepared)
    receive_purchase(smartup, prepared, (10,))
    order_id = sell(external, prepared, sale)
    payments = pay(smartup, prepared, sale, order_id)
    with allure.step("7 · Ikki to‘lovdan so‘ng qarz yopildi va 6 dona qoldi"):
        for identity, number, amount in payments:
            payment = exported(external, finance_api.cashin_export, "cashin", number)
            require_fields(payment, cashin_id=identity, client_code=sale["client"], amount=amount, posted="Y")
        ledger(external, sale["client"], 0, 28000)
        check("To‘lovdan keyin ombor", stock(external, prepared[3], prepared[2]), (6, 6))


case = business_case(
    run_sale, "API-03 · Xarid, kirim, sotuv va ikki to‘lov orqali qarzni yopish",
)


@case
def test_03_sale_with_two_payments(smartup):
    run_sale(smartup)
