"""API-37 · Keep a customer's two contracts and their expiration dates separate."""
from datetime import timedelta

from tests.api.core.client import positive_id
from tests.api.core.endpoints import partners
from tests.api.core.public_client import accepted, check, evidence, one, read_after_import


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
