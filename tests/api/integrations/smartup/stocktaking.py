"""Independently seeded purchase lines for stocktaking and currency checks."""
from decimal import Decimal
from uuid import uuid4

import allure

from tests.api.client import positive_id, require_fields

from .methods import warehouse as wh
from .client import check, evidence, exported, import_one, now
from .invalid_documents import check_absent
from .inventory import balances, quantity
from .warehouse_rooms import ensure_warehouses
from .receipts import create_goods, prepare, purchase_data, purchase_status, receive_purchase
from .warehouse_operations import coded_reason


def purchase_lots(smartup, number, supplier, warehouse, currency, lines):
    _, external, setup = smartup
    data = purchase_data(number, supplier, lines[0][0], warehouse)
    prototype = data["purchase_items"][0]
    data["currency_code"] = currency
    data["purchase_items"] = [
        dict(prototype, external_id=lot + "L", card_code=lot, product_code=product["code"],
             quantity=str(units), price=str(price))
        for product, lot, units, price in lines
    ]
    with purchase_status(setup) as code:
        import_one(external, wh.purchase_import, "purchase", dict(data, status_code=code))
    saved = exported(external, wh.purchase_export, "purchase", number)
    require_fields(saved, supplier_code=supplier, currency_code=currency, posted="Y", warehouse_code=warehouse["code"])
    expected = sorted((p["code"], lot, units, price) for p, lot, units, price in lines)
    actual = sorted((i["product_code"], i["card_code"], Decimal(i["quantity"]), Decimal(i["price"]))
                    for i in saved["purchase_items"])
    check("Kirim partiyalari, soni va narxi", actual, expected)
    evidence("Partiyalar", purchase=saved["purchase_id"], currency=currency, lines=actual)
    return positive_id(saved["purchase_id"])


def count_stock(external, warehouse, goods, expected):
    rows = balances(external, warehouse, conditions=["F", "B"])
    actual = [quantity(rows, warehouse, item) for item in goods]
    check("Uchta mahsulot qoldig‘i", actual, expected)
    evidence("Sanoq", quantities=actual)


def stocktaking_data(ref, warehouse, reason, items):
    return {"external_id": ref, "stocktaking_number": ref, "stocktaking_date": now().strftime("%d.%m.%Y"),
            "warehouse_code": warehouse["code"], "reason_code": reason, "currency_code": "860", "status": "P",
            "stocktaking_items": items}


def stocktaking_case(smartup):
    state, _, setup = smartup
    reason = coded_reason(state, setup, "stocktaking")
    prepared = prepare(smartup)
    ref, _, goods, warehouse = prepared
    receive_purchase(smartup, prepared, (10,))
    item = {"product_code": goods["code"], "inventory_kind": "G", "card_code": ref,
            "external_id": ref, "balance_quantity": "9"}
    return stocktaking_data(ref, warehouse, reason, [item]), goods, warehouse


def run_stocktaking(smartup):
    state, external, setup = smartup
    ref = "QA" + uuid4().hex[:12]
    with allure.step("1 · Uchta yangi tovarni 10 donadan bitta omborga kirim qilish"):
        reason = coded_reason(state, setup, "stocktaking")
        warehouse = ensure_warehouses(smartup)[0]
        supplier = "S" + ref
        vendor = state.send(setup, "legal_person", name=supplier, code=supplier, is_supplier="Y")
        goods = [create_goods(state, setup, "G" + ref + suffix, positive_id(vendor["person_id"])) for suffix in "ABC"]
        lots = [ref + suffix for suffix in "ABC"]
        purchase_lots(smartup, ref, supplier, warehouse, "860",
                      [(p, lot, 10, 5000) for p, lot in zip(goods, lots, strict=True)])
        count_stock(external, warehouse, goods, [10, 10, 10])
    with allure.step("2 · 9 dona sanash, 1 dona ortiqcha va 10 dona sanash"):
        lines = [{"product_code": p["code"], "inventory_kind": "G", "card_code": lot, "external_id": lot}
                 for p, lot in zip(goods, lots, strict=True)]
        items = [dict(lines[0], balance_quantity="9"), dict(lines[1], quantity="1", income_price="5000"),
                 dict(lines[2], balance_quantity="10")]
        data = stocktaking_data(ref, warehouse, reason, items)
        import_one(external, wh.stocktaking_import, "stocktaking", data)
        doc = exported(external, wh.stocktaking_export, "stocktaking", ref)
        identity = positive_id(doc["stocktaking_id"])
        require_fields(doc, status="P", stocktaking_number=ref, warehouse_code=warehouse["code"], reason_code=reason)
        saved = doc["stocktaking_items"]
        check("Eksportdagi satrlar", len(saved), 3)
        actual = {r["product_code"]: (Decimal(r["balance_quantity"]), Decimal(r["quantity"])) for r in saved}
        totals = [9, 11, 10]
        expected = {p["code"]: (10, q - 10) for p, q in zip(goods, totals, strict=True)}
        check("Hisobdagi miqdor va farq", actual, expected)
        evidence("Inventarizatsiya", id=identity, lines=actual)
        count_stock(external, warehouse, goods, totals)
    for index, variant in enumerate(({"quantity": "1", "balance_quantity": "10"}, {}), 3):
        with allure.step(f"{index} · Miqdor maydonlari soni {len(variant)} bo‘lsa hujjat rad etiladi"):
            bad_id = ref + "X" + str(index)
            bad = dict(data, external_id=bad_id, stocktaking_number=bad_id,
                       stocktaking_items=[dict(lines[0], external_id=bad_id + "L", **variant)])
            external.expect_rejection(wh.stocktaking_import, {"stocktaking": [bad]}, reference=bad_id,
                                      reason=r"количеств|кол-во|quantity|остаток|остатка")
            check_absent(external, wh.stocktaking_export, "stocktaking", bad_id)
            count_stock(external, warehouse, goods, totals)
