"""Compare a return against its original order, warehouse lot and client account."""
from decimal import Decimal

from tests.api.core.client import APIError, positive_id
from tests.api.core.endpoints import orders
from tests.api.core.public_client import check, evidence, exported, now
from tests.api.helpers.inventory import stock
from tests.api.helpers.sale import reconciliation


def return_reason(setup):
    reasons = setup.table("anor/mdeal/return/return_reason_list:table", ["reason_id", "code", "state"],
                        filters=["state", "=", "A"])
    codes = sorted(r["code"] for r in reasons if r["code"])
    if not codes:
        raise APIError("Faol va tashqi kodli qaytarish sababi kerak")
    return next((code for code in codes if code.startswith("RET_")), codes[0])


def return_data(prepared, sale, order, reason, number):
    lot, _, product, warehouse = prepared
    stamp = now()
    return {
        "external_id": number, "delivery_number": number, "order_deal_id": order,
        "deal_time": stamp.strftime("%d.%m.%Y %H:%M:%S"), "delivery_date": stamp.strftime("%d.%m.%Y"),
        "room_code": sale["room"], "robot_code": sale["robot"], "sales_manager_code": sale["manager"],
        "person_code": sale["client"], "owner_person_code": sale["client"], "status": "D",
        "payment_type_code": sale["payment"], "currency_code": "860", "return_reason_code": reason,
        "return_products": [{
            "external_id": number + "L", "product_code": product["code"], "warehouse_code": warehouse["code"],
            "card_code": lot, "inventory_kind": "G", "on_balance": "Y", "return_quant": "1",
            "product_price": "7000", "price_type_code": sale["price"], "vat_percent": "0",
        }],
    }


def check_document(external, data):
    row = exported(external, orders.return_export, "return", data["external_id"],
                   ready=lambda doc: doc["status"] == data["status"])
    for field in ("order_deal_id", "status", "delivery_number", "return_reason_code", "person_code", "currency_code"):
        check(field, str(row[field]), data[field])
    # The export reports a credit against the sale.
    check("Eksportdagi qaytarim summasi", Decimal(row["total_amount"]), -7000)
    check("Qatorlar soni", len(row["return_products"]), 1)
    item, requested = row["return_products"][0], data["return_products"][0]
    for key in ("product_code", "card_code", "warehouse_code"):
        check(key, item[key], requested[key])
    check("Miqdor va narx", (Decimal(item["return_quant"]), Decimal(item["product_price"])), (1, 7000))
    check("Qaytarim qatori", Decimal(item["sold_amount"]), -7000)
    return positive_id(row["deal_id"])


def check_return_balance(external, client, prepared, order, debt, advance):
    _, _, product, warehouse = prepared
    expected = 7 if advance else 6
    check("Qoldiq va erkin miqdor", stock(external, warehouse, product), (expected, expected))
    account = reconciliation(external, client)
    net = Decimal(account["ending_debit_amount"] or 0) - Decimal(account["ending_credit_amount"] or 0)
    check("Qaytarimdan keyingi sof qarz", net, debt - advance)
    evidence("Qaytarimdan keyingi hisob", order=order, stock=expected, net=net)
