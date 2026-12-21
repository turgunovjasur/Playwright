"""API-09 · Qoralama va bekor qilingan buyurtmaga pul tushmasligi"""
import allure
import pytest

from tests.api.core.endpoints import finance as finance_api
from tests.api.core.public_client import check, evidence, now
from tests.api.core.reporting import business_case
from tests.api.helpers.payments import cash_movements
from tests.api.helpers.reservations import check_reservation, stocked_sale
from tests.api.helpers.sale import change_status, draft, ledger, payment_box, payment_data, verify_order


pytestmark = pytest.mark.api_external


def check_no_payment(external, sale, number):
    day = now().strftime("%d.%m.%Y")
    rows = external.rows(finance_api.cashin_export, "cashin", {"begin_cashin_date": day, "end_cashin_date": day})
    ids = [row["cashin_id"] for row in rows if row.get("external_id") == number or
           row.get("cashin_number") == number or row.get("client_code") == sale["client"]]
    check("To‘lov eksporti", ids, [])
    check("Mijozning kassa harakatlari", [r["operation_id"] for r in cash_movements(external, sale)], [])
    evidence("Pul o‘zgarmadi", number=number, payments=0, cash_operations=0)


def run_invalid_payment(smartup):
    """1–3. Kirim. 4. Qoralama. 5–6. Ikki rad javobi va kassa. 7. Dalolatnoma."""
    state, external, setup = smartup
    prepared, sale = stocked_sale(smartup)
    with allure.step("4 · Qoralama va yangi mijozning bo‘sh hisobi"):
        order_id = draft(external, prepared, sale)
        check_reservation(external, prepared, sale, order_id, "D", 0)
        check("Dastlabki kassa harakatlari", cash_movements(external, sale), [])
    for step, status in enumerate(("D", "C"), 5):
        with allure.step(f"{step} · {status} holatiga to‘lovni rad qilish va kassani tekshirish"):
            if status == "C":
                change_status(external, order_id, "B#N")
                change_status(external, order_id, "C")
                verify_order(external, prepared, sale, order_id, status)
            number = prepared[0] + "P" + status
            with payment_box(state, setup) as box:
                data = payment_data(sale, order_id, number, box, 10000)
                external.expect_rejection(
                    finance_api.cashin_import, {"cashin": [data]}, reference=number,
                    reason=r"can not pay for this deal|(?:невозможно|нельзя|запрещено).*оплат.*(?:заказ|сделк)"
                           r"|оплат.*(?:заказ|сделк).*(?:невозможн|нельзя|запрещен)",
                )
            check_no_payment(external, sale, number)
            check_reservation(external, prepared, sale, order_id, status, 0)
    with allure.step("7 · Mijozning sof qarzi nol"):
        ledger(external, sale["client"], 0, 0)


case = business_case(
    run_invalid_payment, "API-09 · Qoralama va bekor qilingan buyurtmaga pul tushmasligi",
)


@case
def test_09_reject_invalid_payment(smartup):
    run_invalid_payment(smartup)
