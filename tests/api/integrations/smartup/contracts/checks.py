"""Assertions shared by public methods with the same response contract."""
from datetime import timedelta
from decimal import Decimal

import allure
import pytest

from tests.api.client import positive_id, require_fields
from ..inventory import quantity
from ..methods import products
from ..client import accepted, check, now, one, records


def marks(feature):
    return [pytest.mark.api_external, pytest.mark.api_contract,
            allure.epic("API metodlari"), allure.story(feature)]


def today():
    return now().strftime("%d.%m.%Y")


def today_filter(field):
    day = today()
    return {"begin_" + field: day, "end_" + field: day}


def dated_rows(reply, key, identity, date_field, day):
    rows = records(reply, key, (identity, date_field))
    ids = {positive_id(r[identity]) for r in rows}
    check("Takrorlanmagan ID lar", len(ids), len(rows))
    for row in rows:
        check(date_field, str(row[date_field])[:10], day)
    return rows


def count_page(reply, key, limit, required):
    rows = records(reply, key, required)
    count = int(reply["count"])
    check("Sahifa miqdori", len(rows), min(limit, count))
    return rows


def list_page(reply, identity, *, limit=2, expected_id=None):
    rows = records(reply, "data", (identity,))
    meta = reply["meta"]
    check("Sahifa soni", int(meta["count"]), len(rows))
    check("Limit", len(rows) <= limit, True)
    ids = [positive_id(r[identity]) for r in rows]
    check("ID lar takrorlanmagan", len(set(ids)), len(ids))
    cursor = str(meta["next_cursor"])
    if rows:
        check("Keyingi sahifa kursori", cursor not in ("", "None", "-1"), True)
    else:
        check("Yakuniy cursor", cursor, "-1")
    if expected_id is not None:
        check("Filtrlangan ID", ids, [str(expected_id)])
    return rows


def assert_order(reply, identity, client, product):
    row = one(reply, "order", deal_id=identity, person_code=client, currency_code="860", status="A")
    item = one(row, "order_products", product_code=product)
    check("Miqdor va narx", (Decimal(item["order_quant"]), Decimal(item["product_price"])), (4, 7000))
    check("Buyurtma summasi", Decimal(row["total_amount"]), 28000)


def visit_rows(reply, key, field, day):
    required = ("visit_data", field) if field else ("visit_data",)
    for row in records(reply, key, required):
        visit = row["visit_data"]
        positive_id(visit["visit_id"])
        check("Tashrif sanasi", visit["visit_date"][:10], day)


def selected_row(api, method, field, value, *, result_key=None, expected_id=None):
    reply = method(api, {field + "s": [value]}, headers={"limit": "2"})
    rows = list_page(reply, result_key or field, expected_id=expected_id or value)
    return rows[0]


def stock_on_day(api, method, filial_code, prepared):
    _, _, goods, warehouse = prepared
    day = today()
    filters = {"filial_code": filial_code, "begin_date": day, "end_date": day,
               "warehouse_codes": [{"warehouse_code": warehouse["code"]}]}
    rows = records(method(api, filters), "balance", ("date", "warehouse_code", "product_id", "quantity"))
    for row in rows:
        require_fields(row, date=day, warehouse_code=warehouse["code"])
    return quantity(rows, warehouse, goods)


def check_date_limit(api, method, filial_code):
    end = now()
    filters = {"filial_code": filial_code, "begin_date": (end - timedelta(days=31)).strftime("%d.%m.%Y"),
               "end_date": end.strftime("%d.%m.%Y")}
    api.expect_bad_request(method, filters, code="A02-24-074")


def check_journal_entry(api, method, journal, ref, amount):
    data = journal.document(ref, "I", amount)
    identity, number = journal.save(api, data)
    row = one(method(api, {"external_id": ref}), journal.key, operation_id=identity, posted="Y")
    require_fields(row, operation_number=number, cashflow_kind="I", currency_code="860")
    check("Summa", Decimal(str(row["amount"])), amount)


def check_invalid_entry(api, method, journal, ref, amount):
    before = journal.snapshot(api)
    item = journal.document(ref, "I", amount)
    api.expect_rejection(method, {journal.key: [item]}, reference=ref, reason=r"сумм|amount|больше нуля")
    check("Jurnal", journal.snapshot(api), before)


def product_prices(reply, code, product_id):
    prices = []
    for item in records(reply, "inventory", ("product_id", "price_type")):
        for price in records(item, "price_type", ("price_type_code", "price")):
            require_fields(price, price_type_code=code)
            if str(item["product_id"]) == str(product_id):
                prices.append(Decimal(str(price["price"])))
    return prices


def check_incoming(api, method, journal, ref, amount):
    before = journal.snapshot(api)
    item = journal.document(ref, "I", amount)
    accepted(method(api, {journal.key: [item]}), code=ref)
    identity, _ = journal.read(api, item)
    check("Yangi operatsiya", identity in before, False)
    check("Yakuniy jurnal", journal.snapshot(api), before | {identity: amount})


def read_after_import(read, ready):
    """Re-read a missing or stale export. Never resubmit the import or ignore errors."""
    for attempt in range(1, 4):
        with allure.step(f"Eksportga yozuv kelishini tekshirish · {attempt}/3"):
            result = read()
            if ready(result):
                return result
    return result


def verify_price(api, price, product_id, amount):
    reply = read_after_import(
        lambda: products.product_price_export(api, {"price_type_codes": [price]}),
        lambda data: product_prices(data, price, product_id),
    )
    check("Narx", product_prices(reply, price, product_id), [amount])
