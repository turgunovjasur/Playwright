"""Small, unique reference records for import, export and list checks."""
from tests.api.core.client import positive_id, require_fields

from tests.api.core.public_client import accepted, one
from tests.api.methods import partners, products
from .checks import read_after_import


def group_data(kind, code):
    item = {"code": code, "name": code, "state": "A", kind + "_kind": "I" if kind == "product" else "L",
            kind + "_group_types": [{"code": code + "T", "name": code + "T", "state": "A"}]}
    if kind == "person":
        item["is_required"] = "N"
    return item


def save_group(api, method, kind, code):
    accepted(method(api, {kind + "_group": [group_data(kind, code)]}), code=code)


def export_group(api, method, group, code, *, with_type=True):
    # An unknown code can return the entire catalog until the import becomes visible.
    def ready(reply):
        rows = reply[group]
        if not any(row["code"] == code for row in rows):
            return False
        # A newly created parent may be visible before its first type.
        return len(rows) != 1 or not with_type or bool(rows[0][group + "_types"])

    return read_after_import(lambda: method(api, {"code": code}), ready)


def read_group(api, method, kind, code):
    group = kind + "_group"
    reply = export_group(api, method, group, code)
    row = one(reply, group, name=code, code=code, state="A")
    child = one(row, group + "_types", code=code + "T", state="A")
    return positive_id(row[group + "_id"]), positive_id(child[kind + "_type_id"])


def producer_data(qa_code):
    return {"person_code": qa_code, "code": qa_code, "state": "A"}


def reason_data(qa_code):
    return {"code": qa_code, "name": qa_code, "state": "A"}


def create_qa_robot(api, state, code):
    """Create one dated QA staff position and get its ID without using robot$export by code."""
    room = state.payload("room")["code"]
    item = {"code": code, "robot_name": code, "state": "A", "tracking_enabled": "N",
            "rooms": [{"room_code": room}], "roles": []}
    accepted(partners.robot_import(api, {"robot": [item]}), code=code)
    row = state.user().one("anor/mrf/robot_list:table", ["robot_id", "code"], filters=["code", "=", code])
    require_fields(row, code=code)
    return positive_id(row["robot_id"])


def qa_measure(state, setup, kind):
    """Keep the original units intact. Services and goods have distinct units."""
    code = "QA" + kind + state.code
    table = "anor/mr/product/measure_list:table"
    cols = ["measure_id", "code", "state", "product_kind", "name"]
    filters = ["code", "=", code]
    if not setup.table(table, cols, filters=filters):
        item = setup.model("anor/mr/product/measure+add")
        item.update(name=code, short_name=code, code=code, state="A", product_kind=kind, scale="0")
        setup.call("anor/mr/product/measure+add:save", item)
    saved = setup.one(table, cols, filters=filters)
    require_fields(saved, name=code, state="A", product_kind=kind)
    return code


def product_data(code, measure):
    return {"code": code, "name": code, "short_name": code, "state": "A", "measure_code": measure}


def inventory_data(state, code, measure):
    return dict(product_data(code, measure), inventory_kinds=[{"inventory_kind": "G"}],
                sector_codes=[{"sector_code": state.payload("sector")["code"]}])


def imported_inventory(api, code, *, ready=None, **expected):
    """Only poll an acknowledged inventory import, with a code-only export filter."""
    def visible(reply):
        rows = reply["inventory"]
        if len(rows) != 1 or rows[0]["code"] != code:
            return bool(rows)
        return ready is None or ready(rows[0])

    reply = read_after_import(
        lambda: products.inventory_export(api, {"code": code}), visible,
        pending=("anor/mxsx/mr/inventory$export", 400, "A02-24-122"),
    )
    return one(reply, "inventory", code=code, **expected)


def seed_empty_person_group(api, setup, code):
    """Create an independent legal-person group without the public import under test."""
    route = "anor/mr/person/person_group+add_legal"
    data = setup.model(route, person_kind="L")
    data.update(name=code, group_name=code, code=code, is_required="N")
    setup.call(route + ":save", data)
    reply = export_group(api, partners.person_group_export, "person_group", code, with_type=False)
    group = one(reply, "person_group", code=code, name=code, person_kind="L")
    return positive_id(group["person_group_id"])


def seed_person_group(api, setup, code):
    """Keep the export and list checks independent of the public import endpoint."""
    group_id = seed_empty_person_group(api, setup, code)
    item = setup.model("anor/mr/person/person_type+add", person_group_id=group_id, person_kind="L")
    require_fields(item, person_group_id=group_id, person_group_name=code)
    item.update(name=code + "T", code=code + "T", state="A", order_no="1")
    setup.call("anor/mr/person/person_type+add:save", item)


def attach_qa_service(state, setup, code):
    """Only attach the newly imported QA service to its signed setup sector."""
    head = state.admin(head_filial=True)
    table = "anor/mr/product/service_list:table"
    route = "anor/mr/sector_product_list"
    columns = ["product_id", "name", "code"]
    filters = ["code", "=", code]
    created = head.one(table, columns, filters=filters)
    require_fields(created, name=code, code=code)
    identity = positive_id(created["product_id"])
    query = {"sector_id": state["sector_id"], "product_kind": "S", "attached": "Y"}
    if not head.table(route + ":services", columns, filters=filters, data=query):
        available = head.one(route + ":services", columns, filters=filters, data=dict(query, attached="N"))
        require_fields(available, product_id=identity, name=code, code=code)
        head.call(route + "$attach", {"sector_id": state["sector_id"], "product_ids": [identity]})
    require_fields(setup.one(table, columns, filters=filters), product_id=identity, name=code, code=code)
    return identity
