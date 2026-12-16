"""Reconcile individual order debts, payment documents and client totals."""
from decimal import Decimal

import allure

from tests.api.client import positive_id, require_fields
from tests.regression.test_orders.helpers.flows.settlement import verify_order_offset
from tests.regression.test_orders.helpers.flows.settlement_order import verify_balances

from .client import check, evidence, now
from .inventory import stock
from .receipts import exported, import_one
from .reservations import check_reservation, stocked_sale
from .sale import (
    CASH, ORDER, change_status, check_payment_card, draft, ledger, order_data,
    payment_box, payment_data, record_payment, settlement_case, verify_order,
)


def archived_order(external, prepared, sale, number, units):
    data = order_data(prepared, sale, number=number, units=units, status="A")
    saved = import_one(external, ORDER, "order", data)
    identity = positive_id(saved["deal_id"])
    evidence("Sotuv", order=identity, units=units, amount=units * 7000)
    verify_order(external, prepared, sale, identity, "A", number=number, units=units)
    return identity


def run_targeted_payment(smartup, open_web):
    state, external, web = smartup
    prepared, sale = stocked_sale(smartup)
    reference, _, product, warehouse = prepared
    with allure.step("4 · Bir mijozga 14 000 va 28 000 so‘mlik ikkita qarz yozish"):
        first = archived_order(external, prepared, sale, reference + "A", 2)
        ledger(external, sale["client"], 14000, 0, turnover=14000)
        second = archived_order(external, prepared, sale, reference + "B", 4)
        check("Ikki alohida buyurtma", len({first, second}), 2)
        ledger(external, sale["client"], 42000, 0, turnover=42000)
        check("Sotuvdan keyin", stock(external, warehouse, product), (4, 4))
    with allure.step("5 · Faqat ikkinchi ID bo‘yicha 10 000 so‘m to‘lash"):
        number = reference + "P"
        with payment_box(state, web) as box:
            payment = record_payment(external, sale, second, number, box, 10000)
        ledger(external, sale["client"], 32000, 10000, turnover=42000)
        evidence("To‘lov", payment=payment, target=second, debt=32000)
    page = open_web()
    check_payment_card(page, sale, payment, number, 10000)
    with allure.step("6 · Webda birinchi qarz 14 000, ikkinchisi 18 000 so‘m"):
        case = settlement_case(page, state, sale)
        offset = verify_order_offset(case, order_id=second, amount=10000)
        debts = {first: 14000, second: 18000}
        verify_balances(case, debt=32000, prepayment=0, debts=debts)
        evidence("Web · ikkita qarz", debts=debts, offset=offset, advance=0)


def cash_movements(external, sale):
    day = now().strftime("%d.%m.%Y")
    rows = external.rows("anor/mxsx/mkcs/cash_operation$export", "cash_operation", {
        "begin_operation_date": day, "end_operation_date": day,
    })
    # The counterparty may be stored as an analytic reference, not corr_person_code.
    return [r for r in rows if r.get("corr_person_code") == sale["client"] or any(
        str(ref["ref_id"]) == sale["person_id"] for ref in r["ref_codes"]
    )]


def check_no_payment(external, web, sale, number):
    day = now().strftime("%d.%m.%Y")
    rows = external.rows(CASH + "$export", "cashin", {"begin_cashin_date": day, "end_cashin_date": day})
    ids = [row["cashin_id"] for row in rows if row.get("external_id") == number or
           row.get("cashin_number") == number or row.get("client_code") == sale["client"]]
    check("To‘lov eksporti", ids, [])
    saved = web.table("trade/tcs/cashin_list:table", ["cashin_id", "cashin_number"],
                      filters=["cashin_number", "=", number])
    check("Web · to‘lov ro‘yxati", saved, [])
    check("Mijozning kassa harakatlari", [r["operation_id"] for r in cash_movements(external, sale)], [])
    evidence("Pul o‘zgarmadi", number=number, payments=0, cash_operations=0)


def run_invalid_payment(smartup, open_web):
    state, external, web = smartup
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
            with payment_box(state, web) as box:
                data = payment_data(sale, order_id, number, box, 10000)
                external.expect_rejection(
                    CASH + "$import", {"cashin": [data]}, reference=number,
                    reason=r"can not pay for this deal|(?:невозможно|нельзя|запрещено).*оплат.*(?:заказ|сделк)"
                           r"|оплат.*(?:заказ|сделк).*(?:невозможн|нельзя|запрещен)",
                )
            check_no_payment(external, web, sale, number)
            check_reservation(external, prepared, sale, order_id, status, 0)
    with allure.step("7 · Webda mijoz qarzi va avansi nol"):
        verify_balances(settlement_case(open_web(), state, sale), debt=0, prepayment=0, debts={})


def verify_unallocated(external, sale, case, order_id, number, payment, operation):
    saved = exported(external, CASH, "cashin", number)
    require_fields(saved, cashin_id=payment, posted="Y", cashin_number=number,
                   client_code=sale["client"], currency_code="860")
    check("Saqlangan pul", Decimal(saved["amount"]), 10000)
    check("Kassa operatsiyasi o‘zgarmadi", cash_movements(external, sale), [operation])
    ledger(external, sale["client"], 18000, 10000)
    verify_balances(case, debt=28000, prepayment=10000, debts={order_id: 28000})
    evidence("Pul avansda", order=order_id, payment=payment, debt=28000, advance=10000, net=18000)


def run_cancel_offset(smartup, open_web):
    state, external, web = smartup
    prepared, sale = stocked_sale(smartup)
    number = prepared[0] + "P"
    with allure.step("4 · 28 000 so‘mlik buyurtmaga 10 000 so‘m bog‘lash"):
        order_id = archived_order(external, prepared, sale, prepared[0], 4)
        ledger(external, sale["client"], 28000, 0)
        with payment_box(state, web) as box:
            payment = record_payment(external, sale, order_id, number, box, 10000)
        ledger(external, sale["client"], 18000, 10000)
        operations = cash_movements(external, sale)
        check("Kirim operatsiyalari", len(operations), 1)
        operation = operations[0]
        require_fields(operation, cashflow_kind="I", posted="Y", currency_code="860")
        check("Kassaga tushgan pul", Decimal(operation["amount"]), 10000)
        evidence("Pul kassada", payment=payment, operation=operation["operation_id"])
    with allure.step("5 · Webda 18 000 so‘m qarz, avans yo‘q"):
        case = settlement_case(open_web(), state, sale)
        offset = verify_order_offset(case, order_id=order_id, amount=10000)
        verify_balances(case, debt=18000, prepayment=0, debts={order_id: 18000})
        evidence("Bog‘lanish tasdiqlandi", order=order_id, offset=offset, debt=18000)
    endpoint = CASH + "$offsetting_cancel"
    payload = {"offsetting_cancel": [{"cashin_id": payment}]}
    with allure.step("6 · Bog‘lanish bekor bo‘lganda to‘lov avansga o‘tadi"):
        result = external.call(endpoint, payload)
        check("Bekor qilingan hisob-kitob to‘lovi", [str(row["code"]) for row in result["successes"]], [payment])
        verify_unallocated(external, sale, case, order_id, number, payment, operation)
    with allure.step("7 · Ikkinchi urinish rad etiladi va pul bir marta hisoblanadi"):
        external.expect_rejection(
            endpoint, payload, reference=payment,
            reason=r"offset is not found by cashin|(?:взаиморасч[её]т|зач[её]т).*не найден"
                   r"|не найден.*(?:взаиморасч[её]т|зач[её]т)",
        )
        verify_unallocated(external, sale, case, order_id, number, payment, operation)
        check_payment_card(case.page, sale, payment, number, 10000)
