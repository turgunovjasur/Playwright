"""Failed warehouse imports must not change previously posted documents."""
from tests.api.core.public_client import check, evidence


def check_absent(external, method, kind, number):
    rows = external.rows(method, kind, {"external_id": number})
    field = kind + "_number"
    ids = [row[kind + "_id"] for row in rows
           if row.get("external_id") == number or row.get(field) == number]
    check(f"{kind} · rad etilgan hujjat eksportda yo‘q", ids, [])
    evidence("Hujjat saqlanmadi", kind=kind, number=number)
