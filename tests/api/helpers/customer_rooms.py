"""API-35 · Replace sales-room membership and an address without losing coordinates."""
from tests.api.core.endpoints import partners
from tests.api.core.public_client import check, one, read_after_import


def client_data(code, rooms):
    return {"code": code, "name": code, "short_name": code, "state": "A", "is_client": "Y",
            "is_budgetarian": "N", "address": "QA 1", "latlng": "41.31,69.28",
            "rooms": [{"room_code": room} for room in rooms]}


def read_client(api, data):
    code = data["code"]
    rooms = sorted(r["room_code"] for r in data["rooms"])

    def ready(reply):
        rows = reply["legal_person"]
        if len(rows) != 1 or rows[0]["code"] != code:
            return bool(rows)
        return (rows[0]["address"] == data["address"]
                and sorted(r["room_code"] for r in rows[0]["rooms"]) == rooms)

    reply = read_after_import(
        lambda: partners.legal_person_export(api, {"code": code}), ready,
        pending=("anor/mxsx/mr/legal_person$export", 400, "A02-24-005"),
    )
    row = one(reply, "legal_person", code=code, address=data["address"], is_client="Y", state="A")
    check("Filial eksportidagi zonalar", sorted(r["room_code"] for r in row["rooms"]), rooms)
    return row
