"""API-10 · To‘lovni qarzdan ajratish va takroriy bekor qilish"""
from decimal import Decimal

import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints import finance as finance_api
from tests.api.core.public_client import check, evidence
from tests.api.core.reporting import business_case
from tests.api.helpers.payments import archived_order, cash_movements, verify_cash_in
from tests.api.helpers.reservations import stocked_sale
from tests.api.helpers.sale import ledger, payment_box, record_payment


pytestmark = pytest.mark.api_external


def verify_unallocated(external, sale, order_id, number, payment, operation):
    saved = verify_cash_in(external, number, payment, 10000)
    require_fields(saved, client_code=sale["client"])
    check("Kassa operatsiyasi o‘zgarmadi", cash_movements(external, sale), [operation])
    ledger(external, sale["client"], 18000, 10000)
    evidence("Bekor qilingach sof qarz", order=order_id, payment=payment, net=18000)


def run_cancel_offset(smartup):
    """1–3. Kirim. 4–5. To‘lov va qarz. 6. Bog‘lanishni bekor qilish. 7. Takroriy rad."""
    state, external, setup = smartup
    prepared, sale = stocked_sale(smartup)
    number = prepared[0] + "P"
    with allure.step("4 · 28 000 so‘mlik buyurtmaga 10 000 so‘m bog‘lash"):
        order_id = archived_order(external, prepared, sale, prepared[0], 4)
        ledger(external, sale["client"], 28000, 0)
        with payment_box(state, setup) as box:
            payment = record_payment(external, sale, order_id, number, box, 10000)
        ledger(external, sale["client"], 18000, 10000)
        operations = cash_movements(external, sale)
        check("Kirim operatsiyalari", len(operations), 1)
        operation = operations[0]
        require_fields(operation, cashflow_kind="I", posted="Y", currency_code="860")
        check("Kassaga tushgan pul", Decimal(operation["amount"]), 10000)
        evidence("Pul kassada", payment=payment, operation=operation["operation_id"])
    with allure.step("5 · To‘lov va mijozning sof qarzi"):
        verify_cash_in(external, number, payment, 10000)
        ledger(external, sale["client"], 18000, 10000)
    endpoint = finance_api.cashin_offsetting_cancel
    payload = {"offsetting_cancel": [{"cashin_id": payment}]}
    with allure.step("6 · Bog‘lanish bekor bo‘lganda to‘lov kassada qoladi"):
        result = endpoint(external, payload)
        check("Bekor qilingan hisob-kitob to‘lovi", [str(row["code"]) for row in result["successes"]], [payment])
        verify_unallocated(external, sale, order_id, number, payment, operation)
    with allure.step("7 · Ikkinchi urinish rad etiladi va pul bir marta hisoblanadi"):
        external.expect_rejection(
            endpoint, payload, reference=payment,
            reason=r"offset is not found by cashin|(?:взаиморасч[её]т|зач[её]т).*не найден"
                   r"|не найден.*(?:взаиморасч[её]т|зач[её]т)",
        )
        verify_unallocated(external, sale, order_id, number, payment, operation)


case = business_case(
    run_cancel_offset, "API-10 · To‘lovni qarzdan ajratish va takroriy bekor qilish",
)


@case
def test_10_cancel_payment_offset(smartup):
    run_cancel_offset(smartup)
