"""A supplier return removes only the goods identified by the original receipt."""
from decimal import Decimal

from utils.report_safety import safe_text

from tests.api.core.client import APIError, positive_id
from tests.api.core.endpoints import warehouse as wh
from tests.api.core.public_client import check, evidence, exported, now
from tests.api.helpers.inventory import stock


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
