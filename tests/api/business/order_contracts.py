"""API-37 · Keep a customer's two contracts and their expiration dates separate."""
from datetime import timedelta

import allure

from tests.api.core.client import positive_id, require_fields

from tests.api.core.public_client import accepted, check, evidence, import_one, now, one
from tests.api.contracts.checks import read_after_import
from tests.api.methods import orders, partners
from .reservations import stocked_sale
from .sale import order_data, verify_order


def contract_data(ref, client, start, days):
    return {"external_id": "E" + ref, "code": ref, "contract_number": "N" + ref,
            "name": ref, "person_code": client, "currency_code": "860", "state": "A",
            "contract_date": start.strftime("%d.%m.%Y"),
            "expiry_date": (start + timedelta(days=days)).strftime("%d.%m.%Y")}


def read_contract(api, data):
    reply = read_after_import(
        lambda: partners.contract_export(api, {"external_id": data["external_id"]}),
        lambda r: any(c.get("expiry_date") == data["expiry_date"] for c in r["contract"]),
    )
    fields = ("code", "contract_number", "name", "person_code", "currency_code", "contract_date", "expiry_date")
    row = one(reply, "contract", **{k: data[k] for k in fields})
    return positive_id(row["contract_id"])


def save_contract(api, data):
    accepted(partners.contract_import(api, {"contract": [data]}), code=data["code"])
    return read_contract(api, data)


def verify_conflict(api, first, second, ids):
    """Keep the original external ID type and verify both records even after a server error."""
    conflict = dict(second, contract_id=int(ids[0]))
    evidence("Zid ID lar", internal=conflict["contract_id"], external=conflict["external_id"])
    try:
        reply = partners.contract_import(api, {"contract": [conflict]}, expected_status=400)
        message = reply.get("message", "")
        evidence("Shartnoma rad javobi", code=reply.get("error_code"), reason=message[:200])
        check("Shartnoma ID lari mos kelmadi", reply.get("error_code"), "A02-24-044")
        check("Rad javobida ikkala ID bor", all(v in message for v in (ids[0], second["external_id"])), True)
        check("Yozilgan shartnomalar", reply.get("successes", []), [])
    finally:
        saved = (read_contract(api, first), read_contract(api, second))
        check("Ikkala shartnoma saqlandi", saved, ids)
        evidence("Shartnomalar o‘zgarmadi", first=saved[0], second=saved[1])


def run_order_contracts(smartup):
    _, api, _ = smartup
    prepared, sale = stocked_sale(smartup)
    ref = prepared[0]
    start = now().date()
    with allure.step("4 · Bir mijozning 30 va 60 kunlik ikkita shartnomasi"):
        first = contract_data(ref + "A", sale["client"], start, 30)
        second = contract_data(ref + "B", sale["client"], start, 60)
        ids = (save_contract(api, first), save_contract(api, second))
        check("Ikkita shartnoma", ids[0] != ids[1], True)
        evidence("Shartnomalar", first=ids[0], second=ids[1], customer=sale["client"])
    with allure.step("5 · Faqat ikkinchi shartnomani 90 kungacha uzaytirish"):
        second = contract_data(ref + "B", sale["client"], start, 90)
        check("Ikkinchi shartnoma ID", save_contract(api, second), ids[1])
        check("Birinchi muddat o‘zgarmadi", read_contract(api, first), ids[0])
    with allure.step("6 · Sotuvga ikkinchi shartnomani biriktirib, kartani eksport qilish"):
        data = order_data(prepared, sale, units=2, status="A")
        data["contract_code"] = second["code"]
        order = positive_id(import_one(api, orders.order_import, "order", data)["deal_id"])
        row = verify_order(api, prepared, sale, order, "A", units=2)
        require_fields(row, contract_code=second["code"], contract_number=second["contract_number"])
        evidence("Shartnomali sotuv", order=order, contract=ids[1], expiry=second["expiry_date"])
    with allure.step("7 · Zid ichki va tashqi ID rad etiladi, ikkala muddat saqlanadi"):
        verify_conflict(api, first, second, ids)
