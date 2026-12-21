"""API-41 · Replace the set of orders on one route, preserving both sales."""
from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints import logistics
from tests.api.core.public_client import one, read_after_import
from tests.api.helpers.sale import verify_order


def route_members(row):
    # The nested external_id belongs to logistics, not to the order.
    return sorted(positive_id(r["deal_id"]) for r in row["deals"])


def read_route(api, doc):
    expected = route_members(doc)
    reply = read_after_import(
        lambda: logistics.logistics_export(api, {"external_id": doc["external_id"]}),
        lambda r: len(r["logistics"]) == 1 and route_members(r["logistics"][0]) == expected,
    )
    return one(reply, "logistics", external_id=doc["external_id"],
               expeditor_code=doc["expeditor_code"], van_code=doc["van_code"])


def verify_assignment(api, prepared, sale, order, doc, **expected):
    def assigned(row):
        return row.get("van_code") == doc["van_code"] and row.get("expeditor_code") == doc["expeditor_code"]

    row = verify_order(api, prepared, sale, order, "B#N", ready=assigned, **expected)
    require_fields(row, van_code=doc["van_code"], expeditor_code=doc["expeditor_code"])
