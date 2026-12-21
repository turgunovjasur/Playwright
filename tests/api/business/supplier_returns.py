"""A supplier return removes only the goods identified by the original receipt."""
from decimal import Decimal

import allure

from tests.api.core.client import APIError, positive_id, require_fields
from utils.report_safety import safe_text

from tests.api.methods import warehouse as wh
from tests.api.core.public_client import check, evidence, exported, import_one, now
from .invalid_documents import check_absent
from .inventory import stock
from .receipts import prepare, purchase_data, purchase_status, receipt_data, receive_purchase


def supplier_document(prepared, receipt, number, status):
    lot, supplier, product, warehouse = prepared
    source = receipt["input_items"][0]
    return {
        "external_id": number, "return_number": number, "status": status,
        "return_time": now().strftime("%d.%m.%Y %H:%M:%S"), "currency_code": "860",
        "supplier_code": supplier, "owner_person_code": supplier, "warehouse_code": warehouse["code"],
        "purchase_id": positive_id(source["purchase_id"]),
        "return_items": [{
            "external_id": number + "L", "input_id": positive_id(receipt["input_id"]),
            "input_item_id": positive_id(source["input_item_id"]),
            "purchase_item_id": positive_id(source["purchase_item_id"]),
            "product_code": product["code"], "card_code": lot, "inventory_kind": "G",
            "on_balance": "Y", "quantity": "2", "price": "5000", "vat_percent": "0", "vat_amount": "0",
        }],
    }


def save_return(external, prepared, data):
    number = data["external_id"]
    result = wh.supplier_return_import(external, {"return": [data]}, allow_errors=True)
    accepted = [str(r["code"]) for r in result["successes"]]
    if result.get("errors"):
        if number in accepted and any(str(r["code"]) == number for r in result["errors"]):
            # VAT posting follows the save. Read back the document even if the server reported both outcomes.
            rows = external.rows(wh.supplier_return_export, "return", {"external_id": number})
            evidence("Ikki xil javobdan keyingi holat", reference=number,
                     documents=[(r["return_id"], r["status"]) for r in rows if r["external_id"] == number],
                     stock=stock(external, prepared[3], prepared[2]))
        raise APIError(safe_text(str(result["errors"])[:380]))
    check("Qaytarim qabul qilindi", accepted, [number])
    row = exported(external, wh.supplier_return_export, "return", number,
                   ready=lambda r: r["status"] == data["status"])
    for field in ("return_number", "purchase_id", "supplier_code", "owner_person_code",
                  "currency_code", "warehouse_code", "status"):
        check(field, str(row[field]), data[field])
    lines = row.get("return_items") or []
    if data["status"] == "C" or lines:
        check("Chiqim satrlari", len(lines), 1)
        item = lines[0]
        for field in ("product_code", "purchase_item_id", "input_id", "input_item_id", "card_code"):
            check(field, str(item[field]), data["return_items"][0][field])
        for field in ("quantity", "price", "vat_percent", "vat_amount"):
            check(field, Decimal(item[field] or 0), Decimal(data["return_items"][0][field]))
    identity = positive_id(row["return_id"])
    evidence("Yetkazib beruvchiga qaytarim", identity=identity, purchase=row["purchase_id"],
             status=row["status"], lines=len(lines))
    return identity


def taxed_return(smartup):
    _, external, setup = smartup
    prepared = prepare(smartup)
    ref, supplier, product, warehouse = prepared
    order = purchase_data(ref, supplier, product)
    order["purchase_items"][0].update(price="5600", vat_percent="12", vat_amount="6000")
    with purchase_status(setup) as code:
        import_one(external, wh.purchase_import, "purchase", dict(order, status_code=code))
    saved = exported(external, wh.purchase_export, "purchase", ref)
    item = saved["purchase_items"][0]
    source = positive_id(saved["purchase_id"]), positive_id(item["purchase_item_id"])
    check("QQSli xarid", (Decimal(item["price"]), Decimal(item["vat_percent"]), Decimal(item["vat_amount"])),
          (5600, 12, 6000))
    incoming = receipt_data(warehouse, source, ref + "R", 10)
    import_one(external, wh.input_import, "input", incoming)
    receipt = exported(external, wh.input_export, "input", ref + "R")
    check("QQSli kirim", stock(external, warehouse, product), (10, 10))
    data = supplier_document(prepared, receipt, ref + "V", "C")
    data["return_items"][0].update(price="5600", vat_percent="12", vat_amount="1200")
    identity = save_return(external, prepared, data)
    check("QQSli chiqim", stock(external, warehouse, product), (8, 8))
    evidence("QQSli qaytarim", purchase=source[0], returned=identity, amount=11200, vat=1200, remaining=8)


def run_supplier_return(smartup):
    _, external, setup = smartup
    with allure.step("1 · Bitta yetkazib beruvchi va yangi tovar"):
        prepared = prepare(smartup)
        ref, supplier, product, warehouse = prepared
    receive_purchase(smartup, prepared, (10,))
    receipt = exported(external, wh.input_export, "input", ref + "R1")
    number = ref + "V"
    with allure.step("4 · Qoralama qaytarim 10 dona qoldiqni o‘zgartirmaydi"):
        data = supplier_document(prepared, receipt, number, "D")
        identity = save_return(external, prepared, data)
        check("Qoralamadan keyin", stock(external, warehouse, product), (10, 10))
    with allure.step("5 · Shu ID bilan 2 × 5 000 so‘mlik qaytarimni yakunlash"):
        data.update(return_id=identity, status="C")
        check("Qaytarim ID", save_return(external, prepared, data), identity)
        check("Chiqimdan keyin", stock(external, warehouse, product), (8, 8))
    with allure.step("6 · Noto‘g‘ri status yana 2 dona chiqim qilmaydi"):
        bad = supplier_document(prepared, receipt, number + "X", "X")
        external.expect_rejection(wh.supplier_return_import, {"return": [bad]}, reference=bad["external_id"],
                                  reason=r"статус|status|состоян")
        check_absent(external, wh.supplier_return_export, "return", bad["external_id"])
        check("Rad javobidan keyin", stock(external, warehouse, product), (8, 8))
        saved = exported(external, wh.supplier_return_export, "return", number)
        require_fields(saved, return_id=identity, status="C")
    with allure.step("7 · Alohida QQSli xariddan 2 × 5 600, shu jumladan QQS 1 200"):
        taxed_return(smartup)
