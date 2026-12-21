"""Warehouse documents checked against both stock exports."""
from decimal import Decimal

import allure

from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints import warehouse as wh
from tests.api.core.public_client import check, evidence, exported, import_one, now, read_after_import
from tests.api.helpers.inventory import stock
from tests.api.helpers.receipts import prepare, receive_purchase
from tests.api.helpers.warehouse_rooms import ensure_warehouses


def verify_pair(external, source, destination, product, first, second, *, posted=False):
    def read():
        return [stock(external, w, product) for w in (source, destination)]

    expected = [(first, first), (second, second)]
    pair = read_after_import(read, lambda rows: rows == expected) if posted else read()
    check("Ikki ombordagi jami va erkin qoldiq", pair, expected)
    check("Omborlardagi jami", sum(row[0] for row in pair), 10)
    evidence("Ikki ombor", source=source["warehouse_id"], destination=destination["warehouse_id"],
             quantities=[first, second], total=10)


def save_movement(external, data):
    import_one(external, wh.movement_import, "movement", data)
    doc = exported(external, wh.movement_export, "movement", data["external_id"],
                   ready=lambda row: row["status"] == data["status"])
    for field in ("movement_number", "status", "from_warehouse_code", "to_warehouse_code"):
        check(field, doc[field], data[field])
    items = doc["movement_items"]
    check("Ko‘chirilgan qatorlar", len(items), 1)
    for field in ("product_code", "card_code", "inventory_kind"):
        check(field, items[0][field], data["movement_items"][0][field])
    check("Ko‘chirilgan miqdor", Decimal(items[0]["quantity"]), 4)
    identity = positive_id(doc["movement_id"])
    evidence("Ichki ko‘chirish", movement=identity, status=doc["status"], lot=items[0]["card_code"])
    return identity


def movement_data(prepared, destination, units=4):
    ref, _, goods, source = prepared
    stamp = now().strftime("%d.%m.%Y %H:%M:%S")
    line = {"product_code": goods["code"], "card_code": ref, "inventory_kind": "G", "on_balance": "Y",
            "quantity": str(units), "external_id": ref + "L"}
    data = {"external_id": ref, "movement_number": ref, "from_movement_date": stamp, "to_movement_date": stamp,
            "status": "D", "from_warehouse_code": source["code"], "to_warehouse_code": destination["code"],
            "movement_items": [line]}
    return data


def prepare_movement(smartup):
    with allure.step("1 · Bitta filialda ikkita kodli ombor va bitta yangi tovar"):
        source, destination = ensure_warehouses(smartup, minimum=2)[:2]
        prepared = prepare(smartup, warehouses=[source])
    receive_purchase(smartup, prepared, (10,))
    return prepared, source, destination


def coded_reason(state, setup, kind):
    route = f"anor/mkw/{kind}/reason"
    code = "QA" + kind.upper() + state.code
    filters = ["code", "=", code]
    fields = ["reason_id", "name", "code", "state"]
    if not setup.table(route + "_list:table", fields, filters=filters):
        setup.call(route + "+add:save", {"name": code, "code": code, "state": "A"})
    reason = setup.one(route + "_list:table", fields, filters=filters)
    require_fields(reason, state="A", name=code)
    return code


def writeoff_case(smartup):
    state, _, setup = smartup
    with allure.step("1 · Hisobdan chiqarish sababi va alohida tovar"):
        reason = coded_reason(state, setup, "writeoff")
        prepared = prepare(smartup)
        ref, _, goods, warehouse = prepared
    receive_purchase(smartup, prepared, (10,))
    line = {"product_code": goods["code"], "card_code": ref, "inventory_kind": "G",
            "quantity": "2", "external_id": ref + "L"}
    data = {"external_id": ref, "writeoff_number": ref, "writeoff_date": now().strftime("%d.%m.%Y"),
            "status": "P", "currency_code": "860", "warehouse_code": warehouse["code"], "reason_code": reason,
            "writeoff_items": [line]}
    return data, goods, warehouse
