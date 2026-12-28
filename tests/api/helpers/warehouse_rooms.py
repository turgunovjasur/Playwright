"""Warehouse-to-room links and the warehouses available to an order."""
import allure

from tests.api.core.client import APIError, positive_id, require_fields
from tests.api.core.endpoints import warehouse as wh
from tests.api.core.public_client import check, evidence, read_after_import
from tests.api.core.qa_environment import require_qa_environment


def warehouse_list(setup):
    return setup.table("anor/mkw/warehouse_list:table", ["warehouse_id", "name", "code", "state"],
                     filters=["state", "=", "A"])


def coded_warehouses(state, setup, *, minimum=1, active=None):
    """Select distinct, active warehouses accessible to the setup operator."""
    attached = setup.table("anor/mrf/room_attachment:table_warehouse", ["warehouse_id"],
                           data={"room_id": state["room_id"], "attached": "Y"})
    ids = {str(r["warehouse_id"]) for r in attached}
    rows = warehouse_list(setup) if active is None else active
    result = [w for w in rows if w["code"] and str(w["warehouse_id"]) in ids]
    if len({w["code"] for w in result}) != len(result):
        raise APIError("Ish zonasida bir xil tashqi kodli omborlar bor")
    if len(result) < minimum:
        raise APIError(f"Filial {state['filial_id']}, ish zonasi {state['room_id']} uchun kamida "
                       f"{minimum} ta kodli faol ombor kerak, topildi: {len(result)}")
    return sorted(result, key=lambda w: int(w["warehouse_id"]))


def extra_room(state, setup):
    code = "QA19R" + state.code
    table = "anor/mrf/room_list:table"
    cols = ["room_id", "name", "code", "state"]
    filters = ["code", "=", code]
    if not setup.table(table, cols, filters=filters):
        state.send(setup, "room", name=code, code=code)
    room = setup.one(table, cols, filters=filters)
    require_fields(room, state="A", name=code)
    return room


def ensure_warehouse_type(setup, name, *, code=None):
    """Create only if absent. Existing named types may have a different external code."""
    table = "anor/mkw/warehouse_type_list:table"
    cols = ["warehouse_type_id", "name", "state"]
    filters = ["name", "=", name]
    if not setup.table(table, cols, filters=filters):
        code = code or name
        setup.call("anor/mkw/warehouse_type+add:save", {"name": name, "code": code, "state": "A"})
    row = setup.one(table, cols, filters=filters)
    require_fields(row, name=name, state="A")
    model = setup.model("anor/mkw/warehouse_type+edit", warehouse_type_id=positive_id(row["warehouse_type_id"]))
    require_fields(model, name=name, state="A")
    if code is not None:
        require_fields(model, code=code)
    return name


def ensure_minor_warehouse_type(setup):
    with allure.step("Minor ombor turini tekshirish, yetishmasa yaratish"):
        return ensure_warehouse_type(setup, "Minor")


def save_warehouse(external, data):
    result = wh.warehouse_import(external, {"warehouse": [data]})
    check("Ombor kodi", [r["code"] for r in result["successes"]], [data["code"]])


def read_warehouse(external, data, **filters):
    def ready(rows):
        if len(rows) != 1:
            return bool(rows)
        return sorted(r["room_code"] for r in rows[0]["rooms"]) == expected_rooms

    expected_rooms = sorted(r["room_code"] for r in data["rooms"])
    rows = read_after_import(lambda: external.rows(wh.warehouse_export, "warehouse", filters), ready)
    check("Eksportdagi omborlar", len(rows), 1)
    row = rows[0]
    for field in ("name", "code", "state", "warehouse_type_code", "is_main"):
        check(field, row[field], data[field])
    check("Ombor zonalari", sorted(r["room_code"] for r in row["rooms"]), expected_rooms)
    return positive_id(row["warehouse_id"])


def warehouse_data(state, setup, code, name, rooms):
    type_code = "QA19T" + state.code
    ensure_warehouse_type(setup, type_code, code=type_code)
    return {"code": code, "name": name, "state": "A", "is_main": "N",
            "warehouse_type_code": type_code, "infos": {},
            "rooms": [{"room_code": r["code"]} for r in rooms]}


def ensure_warehouses(smartup, minimum=1, *, active=None):
    """Provision only missing QA warehouses. Never edit or reattach an existing one."""
    state, external, setup = smartup
    found = coded_warehouses(state, setup, minimum=0, active=active)
    if len(found) >= minimum:
        return found
    require_qa_environment(state)
    created = set()
    for index in range(len(found), minimum):
        code = f"9{index + 1:02}{positive_id(state['filial_id'])}"
        with allure.step(f"Tayyorlov · {code} kodli alohida QA ombori"):
            check("Bo‘sh ombor kodi", external.rows(wh.warehouse_export, "warehouse", {"code": code}), [])
            data = warehouse_data(state, setup, code, "QA-" + code, [state.payload("room")])
            save_warehouse(external, data)
            identity = read_warehouse(external, data, code=code)
            check("Qo‘shimcha ombor", identity != str(state["warehouse_id"]), True)
            created.add(identity)
            evidence("Yangi QA ombori", warehouse=identity, code=code)
    attached = coded_warehouses(state, setup, minimum=minimum)
    check("Yangi omborlar ish zonasida", created <= {str(w["warehouse_id"]) for w in attached}, True)
    return attached
