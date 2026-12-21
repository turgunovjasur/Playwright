"""Equipment data isolated to the signed Smartup QA branch and its own room."""
from contextlib import contextmanager

from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints import equipment, partners
from tests.api.core.public_client import accepted, check, now, one
from tests.api.helpers.customer_rooms import client_data, read_client
from tests.api.helpers.warehouse_rooms import ensure_warehouses


@contextmanager
def equipment_enabled(setup):
    """Only enable equipment in this QA inventory context, then restore its prior value."""
    route = "anor/mr/product/inventory_settings"
    before = setup.model(route)
    original = before["ik_equipment_enabled"]
    if original == "Y":
        yield
        return
    check("Uskuna turi", original, "N")
    try:
        setup.call(route + "$save_setting", dict(before, ik_equipment_enabled="Y"))
        require_fields(setup.model(route), ik_equipment_enabled="Y")
        yield
    finally:
        current = setup.model(route)
        if current["ik_equipment_enabled"] != original:
            setup.call(route + "$save_setting", dict(current, ik_equipment_enabled=original))
        require_fields(setup.model(route), ik_equipment_enabled=original)


def equipment_client(smartup, code, *, legal):
    state, api, setup = smartup
    if legal:
        # Xtrade checks both movement parties and the request owner against mr_legal_persons.
        data = client_data(code, [state.payload("room")["code"]])
        accepted(partners.legal_person_import(api, {"legal_person": [data]}), code=code)
        return positive_id(read_client(api, data)["person_id"])
    saved = state.send(setup, "natural_client", first_name=code, code=code)
    pid = positive_id(saved["person_id"])
    setup.call("anor/mrf/room_attachment$attach_natural_person", setup.context(room_id=state["room_id"], person_id=pid))
    return pid


def seed_serial(state, setup, ref, warehouse, owner, product):
    route = "anor/mkw/init_balance/init_client_inventory_balance"
    item = {"product_id": product, "serial_number": ref, "quantity": "1", "price": "5000",
            "inventory_kind": "E", "on_balance": "Y", "person_id": owner}
    data = state.payload("init_balance_uzb")
    data.update(warehouse_id=warehouse["warehouse_id"], person_id=owner, room_id=state["room_id"],
                balance_number=ref, items=[item])
    setup.call(route + "+add$save", data)
    table = route + "_list:table"
    filters = ["balance_number", "=", ref]
    row = setup.one(table, ["balance_id", "posted"], filters=filters)
    require_fields(row, posted="N")
    setup.call(route + "_list$post", {"balance_id": positive_id(row["balance_id"])})
    require_fields(setup.one(table, ["balance_id", "posted"], filters=filters), posted="Y")


def prepare_equipment(smartup, ref, *, legal=False):
    state, _, setup = smartup
    source = ensure_warehouses(smartup)[0]
    code = "EQ" + ref
    created = state.send(setup, "product", name=code, code=code, inventory_kinds=["E"])
    product = positive_id(created["product_id"])
    owner = equipment_client(smartup, "A" + ref, legal=legal)
    return source, code, product, owner


def equipment_document(smartup, ref, kind):
    state, api, setup = smartup
    legal = api.environment.equipment_requires_legal_person
    source, code, product, owner = prepare_equipment(smartup, ref, legal=legal)
    room = state.payload("room")["code"]
    stamp = now().strftime("%d.%m.%Y %H:%M:%S")
    doc = {"external_id": ref, "status": "N", "warehouse_code": source["code"],
           "robot_code": state.payload("robot")["code"], "items": [{"equipment_code": code}]}
    if kind == "request":
        doc.update(request_time=stamp, request_kind="I", person_code="A" + ref, room_code=room)
    else:
        equipment_client(smartup, "B" + ref, legal=legal)
        seed_serial(state, setup, ref, source, owner, product)
        doc["items"][0]["serial_number"] = ref
        doc.update(movement_time=stamp, from_room_code=room, to_room_code=room,
                   from_person_code="A" + ref, to_person_code="B" + ref)
    return doc


def read_equipment(api, kind, doc, status):
    method = equipment.equipment_request_export if kind == "request" else equipment.equipment_movement_export
    row = one(method(api, {"external_id": doc["external_id"]}), "equipment_" + kind,
              external_id=doc["external_id"], status=status, warehouse_code=doc["warehouse_code"])
    one(row, "items", **doc["items"][0])
    return positive_id(row[kind + "_id"])


def submit_equipment(api, method, kind, doc):
    accepted(method(api, {"equipment_" + kind: [doc]}), code=doc["external_id"])
    return read_equipment(api, kind, doc, "N")


def cancel_equipment(api, method, kind, doc, identity):
    item = {kind + "_id": identity, "status": "L"}
    accepted(method(api, {"equipment_" + kind: [item]}), code=identity)
    check("Bekor qilingan hujjat ID", read_equipment(api, kind, doc, "L"), identity)
