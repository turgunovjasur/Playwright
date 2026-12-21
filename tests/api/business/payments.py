"""Check submitted order references, exported payment documents and client totals."""
from decimal import Decimal

import allure

from tests.api.core.client import positive_id, require_fields

from tests.api.methods import orders
from tests.api.methods import finance as finance_api
from tests.api.core.public_client import check, evidence, exported, import_one, now
from .inventory import stock
from .reservations import check_reservation, stocked_sale
from .sale import (
    change_status, draft, ledger, order_data,
    payment_box, payment_data, record_payment, verify_order,
)


def archived_order(external, prepared, sale, number, units, *, price=7000):
    data = order_data(prepared, sale, number=number, units=units, status="A", price=price)
    saved = import_one(external, orders.order_import, "order", data)
    identity = positive_id(saved["deal_id"])
    evidence("Sotuv", order=identity, units=units, amount=units * price)
    verify_order(external, prepared, sale, identity, "A", number=number, units=units, price=price)
    return identity


def verify_cash_in(external, number, payment, amount):
    saved = exported(external, finance_api.cashin_export, "cashin", number)
    require_fields(saved, cashin_id=payment, posted="Y", cashin_number=number, currency_code="860")
    check("Saqlangan pul", Decimal(str(saved["amount"])), amount)
    return saved


def run_targeted_payment(smartup):
    state, external, setup = smartup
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
        with payment_box(state, setup) as box:
            payment = record_payment(external, sale, second, number, box, 10000)
        ledger(external, sale["client"], 32000, 10000, turnover=42000)
        evidence("To‘lov", payment=payment, target=second, debt=32000)
    with allure.step("6 · Ikkala buyurtma va qabul qilingan summa"):
        verify_order(external, prepared, sale, first, "A", number=reference + "A", units=2)
        verify_order(external, prepared, sale, second, "A", number=reference + "B")
        verify_cash_in(external, number, payment, 10000)
        ledger(external, sale["client"], 32000, 10000, turnover=42000)


def cash_movements(external, sale):
    day = now().strftime("%d.%m.%Y")
    rows = external.rows(finance_api.cash_operation_export, "cash_operation", {
        "begin_operation_date": day, "end_operation_date": day,
    })
    # The counterparty may be stored as an analytic reference, not corr_person_code.
    return [r for r in rows if r.get("corr_person_code") == sale["client"] or any(
        str(ref["ref_id"]) == sale["person_id"] for ref in r["ref_codes"]
    )]


def check_no_payment(external, sale, number):
    day = now().strftime("%d.%m.%Y")
    rows = external.rows(finance_api.cashin_export, "cashin", {"begin_cashin_date": day, "end_cashin_date": day})
    ids = [row["cashin_id"] for row in rows if row.get("external_id") == number or
           row.get("cashin_number") == number or row.get("client_code") == sale["client"]]
    check("To‘lov eksporti", ids, [])
    check("Mijozning kassa harakatlari", [r["operation_id"] for r in cash_movements(external, sale)], [])
    evidence("Pul o‘zgarmadi", number=number, payments=0, cash_operations=0)


def run_invalid_payment(smartup):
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


def verify_unallocated(external, sale, order_id, number, payment, operation):
    saved = verify_cash_in(external, number, payment, 10000)
    require_fields(saved, client_code=sale["client"])
    check("Kassa operatsiyasi o‘zgarmadi", cash_movements(external, sale), [operation])
    ledger(external, sale["client"], 18000, 10000)
    evidence("Bekor qilingach sof qarz", order=order_id, payment=payment, net=18000)


def run_cancel_offset(smartup):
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
