"""Compare a return against its original order, warehouse lot and client account."""
from decimal import Decimal

import allure

from tests.api.core.client import APIError, positive_id

from tests.api.methods import orders
from tests.api.core.public_client import check, evidence, exported, import_one, now
from .inventory import stock
from .payments import archived_order
from .reservations import stocked_sale
from .sale import ledger, pay, reconciliation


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


def run_customer_return(smartup):
    _, external, setup = smartup
    reason = return_reason(setup)
    for paid in (True, False):
        with allure.step("To‘langan sotuv" if paid else "Ochiq qarzli sotuv"):
            prepared, sale = stocked_sale(smartup)
            reference = prepared[0]
            with allure.step("4 · 4 dona sotish va mijoz hisobini tekshirish"):
                order = archived_order(external, prepared, sale, reference, 4)
                ledger(external, sale["client"], 28000, 0)
                if paid:
                    pay(smartup, prepared, sale, order)
                debt = 0 if paid else 28000
            number = reference + "R"
            data = return_data(prepared, sale, order, reason, number)
            with allure.step("5 · Bir dona qoralama qaytarim ombor va qarzni o‘zgartirmaydi"):
                import_one(external, orders.return_import, "return", data)
                identity = check_document(external, data)
                evidence("Qoralama", order=order, returned=identity, paid=paid, reason=reason)
                check_return_balance(external, sale["client"], prepared, order, debt, 0)
            with allure.step("6 · O‘sha qaytarimni arxivlash va sof qarzdagi 7 000 so‘m farqni tekshirish"):
                data.update(deal_id=identity, status="A")
                import_one(external, orders.return_import, "return", data)
                check("Qaytarim ID", check_document(external, data), identity)
                check_return_balance(external, sale["client"], prepared, order, debt, 7000)
            with allure.step("7 · Noma’lum sabab bilan boshqa qaytarim saqlanmaydi"):
                bad = return_data(prepared, sale, order, "BAD" + reference, number + "X")
                external.expect_rejection(orders.return_import, {"return": [bad]}, reference=bad["external_id"],
                                          reason=r"причин.*возврат|return reason")
                saved = check_document(external, data)
                check("Dastlabki qaytarim o‘zgarmadi", saved, identity)
                invalid = external.rows(orders.return_export, "return", {"external_id": bad["external_id"]})
                check("Rad etilgan qaytarim", [r for r in invalid if r.get("external_id") == bad["external_id"]], [])
                check_return_balance(external, sale["client"], prepared, order, debt, 7000)
