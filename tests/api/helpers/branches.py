"""Branch settings shared by the setup and dedicated business test branches."""
from tests.shared.inventory_routes import INVENTORY_TABLE
from tests.api.core.client import APIError, positive_id, require_fields


PAYMENTS = "anor/mkr/payment_type_list"
BRANCH_ENTITIES = {
    "legal_person": ("anor/mr/person/legal_person_list:table", "person_id"),
    "natural_client": ("anor/mr/person/natural_person_list:table", "person_id"),
    "natural_person": ("anor/mr/person/natural_person_list:table", "person_id"),
    "price_type_uzb": ("anor/mkr/price_type_list:table", "price_type_id"),
    "product": (INVENTORY_TABLE, "product_id"),
    "robot": ("anor/mrf/robot_list:table", "robot_id"),
    "room": ("anor/mrf/room_list:table", "room_id"),
    "sector": ("anor/mr/sector_list:table", "sector_id"),
}


def legal_person_types(api):
    model = api.model("anor/mr/person/legal_person+add")
    return [{"person_group_id": row[0]} for row in model.get("person_groups", [])]


def verify_branch(api, filial_id, *, name, legal_person_code):
    view = api.model("anor/mr/filial_view", filial_id=filial_id)
    require_fields(view, name=name, legal_person_code=legal_person_code,
                   base_currency_name="Узбекский сум", state="A")
    return view


def attach_payment_types(api, rows):
    if rows:
        api.call(PAYMENTS + "+attach$attach",
                 api.context(payment_type_id=[row["payment_type_id"] for row in rows]))


def ensure_cash_payment(api):
    cash = ["name", "=", "Наличные деньги"]
    if not api.table(PAYMENTS + ":table", ["payment_type_id"], filters=cash):
        row = api.one(PAYMENTS + "+attach:table", ["payment_type_id"], filters=cash)
        attach_payment_types(api, [row])
    return api.one(PAYMENTS + ":table", ["payment_type_id", "state"], filters=cash)


def attach_branch_price_type(api, room_id, price_type_id):
    api.call("anor/mkr/price_type_list+attach$attach",
             api.context(room_id=room_id, price_type_id=price_type_id))


def warehouse_by_name(api, name):
    return api.one("anor/mkw/warehouse_list:table", ["warehouse_id", "name", "state"],
                   filters=["name", "=", name])


def ensure_branch_entity(api, state, contract, suffix, **fields):
    """Reuse only an exact code/name match. Read back newly created IDs."""
    route, key = BRANCH_ENTITIES[contract]
    code = f"{state.code}-{suffix}"
    query = dict(filters=["code", "=", code], data={})
    columns = [key, "code", "name"]
    rows = api.table(route, columns, **query)
    if not rows:
        result = state.send(api, contract, code=code, **fields)
        row = api.one(route, columns, **query)
        require_fields(row, **{key: positive_id(result[key])})
    elif len(rows) == 1:
        row = rows[0]
    else:
        raise APIError(f"{route}: {code} kodi takrorlangan")
    require_fields(row, code=code, name=fields.get("name") or fields["first_name"])
    return positive_id(row[key])
