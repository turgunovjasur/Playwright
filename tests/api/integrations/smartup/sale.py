"""Public order and cash-in documents, reconciliation and inventory."""
from contextlib import contextmanager
from decimal import Decimal
from uuid import uuid4

import allure

from tests.api.client import positive_id, require_fields

from .methods import orders
from .methods import finance as finance_api
from .client import check, evidence, exported, import_one, now
from .inventory import balances, quantity, stock
from .receipts import prepare, receive_purchase


def natural_customer(state, setup, reference):
    client = "C" + reference
    person = state.send(setup, "natural_client", first_name=client, code=client)
    person_id = positive_id(person["person_id"])
    setup.call("anor/mrf/room_attachment$attach_natural_person",
             setup.context(room_id=state["room_id"], person_id=person_id))
    row = setup.one("anor/mrf/room_attachment:table_natural_person", ["person_id", "name"],
                  filters=["person_id", "=", person_id], data={"room_id": state["room_id"], "attached": "Y"})
    require_fields(row, name=client)
    return client, person_id


def prepare_sale(smartup, prepared, *, customer=None):
    state, _, setup = smartup
    reference, _, product, _ = prepared
    client, person_id = customer if customer is not None else natural_customer(state, setup, reference)
    price_type = state["price_type_id_uzb"]
    setup.call("anor/mr/product/product_set_price$save",
             {"product_id": product["id"], "prices": [{"price_type_id": price_type, "card_id": "-1", "price": "7000"}]})
    payment = setup.one("anor/mkr/payment_type_list:table", ["payment_type_id", "code", "name"],
                      filters=["payment_type_id", "=", state["payment_type_id"]])
    require_fields(payment, name="Наличные деньги")
    sale = {"client": client, "person_id": person_id, "payment": payment["code"],
            "room": state.payload("room")["code"], "robot": state.payload("robot")["code"],
            "manager": state.payload("natural_person")["code"], "price": state.payload("price_type_uzb")["code"]}
    evidence("Savdo ma’lumotlari", client=client, person_id=person_id, price=7000)
    return sale


def reconciliation_data(client):
    day = now().strftime("%Y-%m-%d")
    return {
        "person_code": client, "currency_code": "860", "begin_date": day + "T00:00:00",
        "end_date": day + "T23:59:59",
    }


def reconciliation(external, client):
    return finance_api.reconciliation_acts_export(external, reconciliation_data(client))


def ledger(external, client, debt, paid, *, turnover=28000):
    values = reconciliation(external, client)

    def amount(field):
        raw = values[field + "_amount"]
        return Decimal(0) if raw in (None, "") else Decimal(str(raw))

    check("Boshlang‘ich qarz va avans", (amount("opening_debit"), amount("opening_credit")), (0, 0))
    check("Dalolatnoma · qarz va avans", (amount("ending_debit"), amount("ending_credit")), (debt, 0))
    check("Dalolatnoma · sof aylanma", amount("total_debit") - amount("total_credit"), debt)
    if not paid and not debt:
        check("Moliyaviy aylanma yo‘q", (amount("total_debit"), amount("total_credit")), (0, 0))
    if paid or debt:
        check("Sotuv debeti va to‘lovlar krediti",
              (amount("total_debit"), amount("total_credit")), (turnover, paid))
        payments = sorted(Decimal(row["credit_amount"]) for row in values["document_list"]
                          if row["doc_type"] == "P" and row.get("credit_amount"))
        check("Dalolatnomadagi to‘lovlar", payments, {0: [], 10000: [10000], 28000: [10000, 18000]}[paid])


def order_data(prepared, sale, *, number=None, units=4, status="D", price=7000):
    lot, _, product, warehouse = prepared
    reference = number or lot
    stamp = now()
    data = {"external_id": reference, "delivery_number": reference,
            "delivery_date": stamp.strftime("%d.%m.%Y"), "deal_time": stamp.strftime("%d.%m.%Y %H:%M:%S.0"),
            "status": status, "person_code": sale["client"], "owner_person_code": sale["client"],
            "payment_type_code": sale["payment"], "sales_manager_code": sale["manager"],
            "room_code": sale["room"], "robot_code": sale["robot"], "currency_code": "860",
            "order_products": [{"product_code": product["code"], "warehouse_code": warehouse["code"],
                                "card_code": lot, "external_id": reference + "G", "inventory_kind": "G",
                                "on_balance": "Y", "order_quant": str(units), "product_price": str(price),
                                "price_type_code": sale["price"]}]}
    return data


def draft(external, prepared, sale):
    result = import_one(external, orders.order_import, "order", order_data(prepared, sale))
    return positive_id(result["deal_id"])


def verify_order(external, prepared, sale, order_id, status, *, number=None, units=4, price=7000):
    reference, _, product, warehouse = prepared
    reference = number or reference
    rows = external.rows(orders.order_export, "order", {"deal_id": order_id})
    check("Buyurtma ID bo‘yicha", len(rows), 1)
    saved = rows[0]
    require_fields(saved, deal_id=order_id, status=status, delivery_number=reference,
                   person_code=sale["client"], currency_code="860")
    check("Order summasi", Decimal(saved["total_amount"]), units * price)
    check("Order qatorlari", len(saved["order_products"]), 1)
    line = saved["order_products"][0]
    require_fields(line, product_code=product["code"], product_id=product["id"])
    check("Order miqdori va narxi", (Decimal(line["order_quant"]), Decimal(line["product_price"])), (units, price))
    if line.get("warehouse_code"):
        check("Order ombori", line["warehouse_code"], warehouse["code"])
    return saved


def change_status(external, order_id, status):
    result = orders.order_change_status(external, {"order": [{"deal_id": order_id, "status": status}]})
    check("Status tasdig‘i", len(result["successes"]), 1)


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


@contextmanager
def payment_box(state, setup):
    """Keep the original QA cashbox mappings and restore an initially blank integration code."""
    box = setup.one("anor/mrf/room_attachment:table_cashbox", ["cashbox_id", "name", "code"],
                  filters=["name", "=", "Основная касса"], data={"room_id": state["room_id"], "attached": "Y"})
    if box["code"]:
        yield box["code"]
        return

    def read():
        return setup.model("anor/mkcs/cashbox+edit", cashbox_id=box["cashbox_id"])

    def save(snapshot, code):
        data = {k: snapshot[k] for k in ("cashbox_id", "name", "responsible_person_id", "state")}
        setup.call("anor/mkcs/cashbox+edit:save", {
            **data, "code": code, "room_ids": [r[0] for r in snapshot["rooms"]],
            "currency_ids": [r[0] for r in snapshot["currencies"]],
        })

    original = read()
    require_fields(original, state="A", code="", name=box["name"])
    token = "QA" + uuid4().hex[:10]
    try:
        save(original, token)
        require_fields(read(), code=token)
        yield token
    finally:
        current = read()
        if current.get("code") == token:
            save(current, original["code"])
        restored = read()
        for key in ("code", "state", "rooms", "currencies", "responsible_person_id", "name"):
            check(f"Kassa · {key}", restored[key], original[key])
        evidence("Kassa sozlamalari tiklandi", id=box["cashbox_id"])


def payment_data(sale, order_id, number, box, amount):
    stamp = now()
    data = {"external_id": number, "cashin_number": number, "client_code": sale["client"],
            "deal_id": order_id, "payment_type_code": sale["payment"], "cashbox_code": box,
            "cashin_time": stamp.strftime("%d.%m.%Y %H:%M:%S"), "cashin_date": stamp.strftime("%d.%m.%Y"),
            "currency_code": "860", "amount": str(amount), "posted": "Y"}
    return data


def verify_payment(external, sale, number, box, amount):
    saved = exported(external, finance_api.cashin_export, "cashin", number)
    require_fields(saved, cashin_number=number, client_code=sale["client"], currency_code="860",
                   cashbox_code=box, posted="Y", payment_type_code=sale["payment"])
    check("To‘lov summasi", Decimal(saved["amount"]), amount)
    payment_id = positive_id(saved["cashin_id"])
    return payment_id


def record_payment(external, sale, order_id, number, box, amount):
    data = payment_data(sale, order_id, number, box, amount)
    import_one(external, finance_api.cashin_import, "cashin", data)
    return verify_payment(external, sale, number, box, amount)


def pay(smartup, prepared, sale, order_id):
    state, external, setup = smartup
    reference, _, product, warehouse = prepared
    results = []
    with payment_box(state, setup) as box:
        for index, (amount, debt) in enumerate(((10000, 18000), (18000, 0)), 1):
            with allure.step(f"6.{index} · {amount} so‘mlik to‘lovdan keyin {debt} so‘m qarz"):
                number = f"{reference}P{index}"
                payment_id = record_payment(external, sale, order_id, number, box, amount)
                results.append((payment_id, number, amount))
                ledger(external, sale["client"], debt, sum(item[2] for item in results))
                check("To‘lov omborni o‘zgartirmaydi", stock(external, warehouse, product), (6, 6))
                evidence("To‘lov", id=payment_id, paid=amount, debt=debt, order=order_id)
    check("Alohida to‘lovlar", len({p[0] for p in results}), 2)
    return results


def run_sale(smartup):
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
