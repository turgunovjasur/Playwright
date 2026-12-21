"""Warehouse documents checked against both stock exports."""
from decimal import Decimal

import allure

from tests.api.core.client import positive_id, require_fields

from tests.api.methods import warehouse as wh
from tests.api.core.public_client import check, evidence, exported, import_one, now, read_after_import
from .invalid_documents import check_absent
from .inventory import check_stock_after_import, stock
from .warehouse_rooms import ensure_warehouses
from .receipts import prepare, receive_purchase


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


def run_movement(smartup):
    _, external, _ = smartup
    prepared, source, destination = prepare_movement(smartup)
    ref, _, goods, _ = prepared
    with allure.step("4 · Qoralamada A da 10 dona va B da 0 dona"):
        verify_pair(external, source, destination, goods, 10, 0)
        data = movement_data(prepared, destination)
        identity = save_movement(external, data)
        verify_pair(external, source, destination, goods, 10, 0)
    with allure.step("5 · Shu ID bilan yakunlanganda 6 va 4 dona qoladi"):
        check("Hujjat ID", save_movement(external, dict(data, status="C", movement_id=identity)), identity)
        verify_pair(external, source, destination, goods, 6, 4, posted=True)
    with allure.step("6 · Nol miqdorli alohida hujjat rad etiladi"):
        bad = dict(data, external_id=ref + "X", movement_number=ref + "X", status="C",
                   movement_items=[dict(data["movement_items"][0], external_id=ref + "XL", quantity="0")])
        external.expect_rejection(wh.movement_import, {"movement": [bad]},
                                  reference=bad["external_id"], reason=r"A02-24-087")
        verify_pair(external, source, destination, goods, 6, 4)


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


def check_writeoff(external, data, amount):
    def updated(row):
        items = row["writeoff_items"]
        return len(items) != 1 or Decimal(items[0]["quantity"]) == amount

    doc = exported(external, wh.writeoff_export, "writeoff", data["external_id"], ready=updated)
    for field in ("warehouse_code", "reason_code", "currency_code", "writeoff_number", "status"):
        check(field, doc[field], data[field])
    check("Chiqim qatori", len(doc["writeoff_items"]), 1)
    item = doc["writeoff_items"][0]
    for key in ("product_code", "card_code", "inventory_kind"):
        check(key, item[key], data["writeoff_items"][0][key])
    check("Hisobdan chiqarildi", Decimal(item["quantity"]), amount)
    identity = positive_id(doc["writeoff_id"])
    evidence("Chiqim", id=identity, units=amount, lot=item["card_code"])
    return identity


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


def run_writeoff(smartup):
    external = smartup[1]
    data, goods, warehouse = writeoff_case(smartup)
    ref = data["external_id"]
    line = data["writeoff_items"][0]
    with allure.step("4 · 2 dona hisobdan chiqarilganda 8 dona qoladi"):
        import_one(external, wh.writeoff_import, "writeoff", data)
        identity = check_writeoff(external, data, 2)
        check_stock_after_import("Dastlabki chiqim", external, warehouse, goods, (8, 8))
    with allure.step("5 · Shu ID da 2 dan 3 ga tahrirlanganda 7 dona qoladi"):
        line["quantity"] = "3"
        import_one(external, wh.writeoff_import, "writeoff", dict(data, writeoff_id=identity))
        check("Yagona chiqim", check_writeoff(external, data, 3), identity)
        check_stock_after_import("Tahrirdan keyin", external, warehouse, goods, (7, 7))
    with allure.step("6 · Noma’lum mahsulot bilan yangi hujjat rad etiladi"):
        bad = dict(data, external_id=ref + "X", writeoff_number=ref + "X",
                   writeoff_items=[dict(line, product_code="BAD" + ref, external_id=ref + "XL")])
        external.expect_rejection(wh.writeoff_import, {"writeoff": [bad]}, reference=bad["external_id"],
                                  reason=r"товар|номенклатур|ТМЦ|product|продукт")
        check_absent(external, wh.writeoff_export, "writeoff", bad["external_id"])
        check("Saqlangan chiqim", check_writeoff(external, data, 3), identity)
        check("Rad javobidan keyin", stock(external, warehouse, goods), (7, 7))
