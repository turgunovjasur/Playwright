"""Independently seeded purchase lines for stocktaking and currency checks."""
from decimal import Decimal

from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints import warehouse as wh
from tests.api.core.public_client import check, evidence, exported, import_one, now
from tests.api.helpers.receipts import prepare, purchase_data, purchase_status, receive_purchase
from tests.api.helpers.warehouse_operations import coded_reason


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
