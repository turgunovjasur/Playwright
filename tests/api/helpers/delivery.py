"""Delivery attachment must preserve the order, reservation and omitted fields."""
from tests.api.core.client import positive_id, require_fields
from tests.api.core.public_client import evidence


def delivery_vehicle(state, setup):
    code = "QA" + state.code
    table = "anor/mrf/van_list:table"
    cols = ["van_id", "code", "van_number", "name", "state"]
    filters = ["code", "=", code]
    if not setup.table(table, cols, filters=filters):
        setup.call("anor/mrf/van+add:save", {
            "code": code, "van_number": code, "name": code, "carrying": "1000",
            "state": "A", "van_kind": "C", "user_ids": [],
        })
    van = setup.one(table, cols, filters=filters)
    require_fields(van, code=code, van_number=code, name=code, state="A")
    evidence("QA transporti", van=positive_id(van["van_id"]), number=code)
    return code
