"""Provision the dedicated regression VAT data with the existing admin session."""
from secrets import token_hex

import allure

from tests.api.client import APIError, positive_id, require_fields
from tests.regression.test_orders.helpers.discounts import parse_amount


BRANCH = "QA-Order-MIG-0412"
PREFIX = "QAOM0412"
CASH = "Наличные деньги"
WAREHOUSE = "Основной склад"
ROOM = "anor/mrf/room_attachment"


def _entity(api, state, contract, route, key, suffix, **fields):
    """Reuse only an exact code/name match. Read back newly created IDs."""
    code = f"{PREFIX}-{suffix}"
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


def _staff(api, state):
    """The importer needs a staffed sales position, even for an admin's draft."""
    role = api.one("anor/mrf/robot+add:roles", ["role_id", "name"],
                   filters=["name", "=", "Торговый представитель"])
    state.values["role_id"] = positive_id(role["role_id"])
    robot = _entity(api, state, "robot", "anor/mrf/robot_list:table", "robot_id",
                    "staff", name=PREFIX + "-staff")
    current = api.model("anor/mrf/robot+edit", robot_id=robot)
    if ([str(row[0]) for row in current["roles"]] != [state["role_id"]]
            or [str(row[0]) for row in current["rooms"]] != [state["room_id"]]):
        raise APIError("QQS test shtatining savdo roli yoki ish zonasi mos kelmadi")
    name = PREFIX + "-operator"
    login = name.lower()
    if not current["person_id"]:
        person = _entity(api, state, "natural_person", "anor/mr/person/natural_person_list:table",
                         "person_id", "operator", first_name=name)
        if api.table("anor/mr/user_list:table", ["user_id"], filters=["code", "=", name], data={}):
            raise APIError("QQS operatori mavjud, lekin test shtatiga bog‘lanmagan")
        # This user is only a document reference. Never sign in or buy a license.
        state.values.update(user_person_id=person, robot_id=robot)
        result = state.send(api, "user", user_id=person, name=name, code=name,
                            login=login, password="Qa9!" + token_hex(10))
        current = api.model("anor/mrf/robot+edit", robot_id=robot)
        require_fields(current, person_id=person)
        require_fields(result, user_id=person)
    user = api.model("anor/mr/user_view", user_id=positive_id(current["person_id"]))
    require_fields(user, login=login, state="A", person_name=name,
                   robot_names=PREFIX + "-staff", filial_names=BRANCH)


def _attach(api, room, kind, key, identity):
    endpoint = ROOM + ":table_" + kind
    where = dict(filters=[key, "=", identity])
    data = {"room_id": room, "attached": "Y"}
    if not api.table(endpoint, [key], data=data, **where):
        api.one(endpoint, [key], data={**data, "attached": "N"}, **where)
        value = identity if kind in ("natural_person", "price_type") else [identity]
        api.call(ROOM + "$attach_" + kind, api.context(room_id=room, **{key: value}))
    api.one(endpoint, [key], data=data, **where)


@allure.step("«Обмен» narx turini QQS filiali va ish zonasiga biriktirish")
def _exchange_price(api, room):
    """The order editor shows the exchange tab only for an attached system price."""
    route = "anor/mkr/price_type_list"
    columns = ["price_type_id", "name", "code"]
    code = "PRCT:5"
    where = ["code", "=", code]
    matches = api.table(route + ":table", columns, filters=where)
    if not matches:
        catalog = api.one(route + "+attach:table", columns, filters=where)
        require_fields(catalog, name="Обмен", code=code)
        price_id = positive_id(catalog["price_type_id"])
        api.call(route + "+attach$attach", api.context(room_id=room, price_type_id=price_id))
        price = api.one(route + ":table", columns, filters=where)
        require_fields(price, price_type_id=price_id)
    elif len(matches) == 1:
        price = matches[0]
    else:
        raise APIError("QQS filialida «Обмен» narx turi takrorlangan")
    require_fields(price, name="Обмен", code=code)
    _attach(api, room, "price_type", "price_type_id", positive_id(price["price_type_id"]))


@allure.step("Almashuv tovari uchun asosiy omborda 2 dona erkin qoldiqni tekshirish")
def _exchange_stock(api, product):
    """The admin can inspect stock but cannot post inventory transactions."""
    rows = api.table("anor/mr/product/inventory_view:balances", ["warehouse_name", "quant_free"],
                     filters=["warehouse_name", "=", WAREHOUSE], data={"product_id": product})
    available = sum(parse_amount(str(row["quant_free"] or 0)) for row in rows)
    if available < 2:
        raise APIError(f"{BRANCH}, {WAREHOUSE}: {PREFIX}-Swap uchun 2 dona kerak, erkin qoldiq {available}")


def _price(api, product, price_type):
    route = "anor/mr/product/product_set_price"

    def read():
        model = api.model(route, product_id=product)
        return [r[5] for r in model["prices"] if str(r[0]) == price_type and str(r[3]) == "-1"]

    prices = read()
    if not prices or prices in ([""], [None]):
        api.call(route + "$save", {"product_id": product, "prices": [
            {"price_type_id": price_type, "card_id": "-1", "price": "1120"},
        ]})
        prices = read()
    if len(prices) != 1 or parse_amount(str(prices[0])) != 1120:
        raise APIError("QQSli test mahsulotining narxi 1 120 so‘m bo‘lishi kerak")


@allure.step("API orqali 12% QQSli filialni yaratish yoki mavjud filialni tekshirish")
def prepare_vat_branch(state, branch, prefix, *, exchange=False):
    head = state.admin(head_filial=True)
    table = "anor/mr/filial_list:table"
    query = ["name", "=", branch]
    rows = head.table(table, ["filial_id"], filters=query)
    managed = (branch, prefix) == (BRANCH, PREFIX)
    if not rows and managed:
        model = head.model("anor/mr/person/legal_person+add")
        owner = _entity(head, state, "legal_person", "anor/mr/person/legal_person_list:table",
                        "person_id", "org", name=BRANCH + " QA",
                        person_types=[{"person_group_id": r[0]} for r in model.get("person_groups", [])])
        state.values["legal_person_id"] = owner
        result = state.send(head, "filial", name=branch, vat_enabled="Y", vat_percent="12")
        row = head.one(table, ["filial_id"], filters=query)
        require_fields(row, filial_id=positive_id(result["filial_id"]))
    elif len(rows) == 1:
        row = rows[0]
    else:
        raise APIError(f"{branch}: 12% QQSli yagona test filiali kerak, topildi: {len(rows)}")
    branch_id = positive_id(row["filial_id"])
    view = head.model("anor/mr/filial_view", filial_id=branch_id)
    if parse_amount(str(view.get("filial_vat_percent") or 0)) != 12:
        raise APIError(f"{branch}: QQS 12% bo‘lishi kerak")
    # Keep externally provisioned branches read-only during setup.
    api = head.use_filial(branch_id)
    if managed and view.get("legal_person_code") == PREFIX + "-org":
        require_fields(view, name=branch, state="A", base_currency_name="Узбекский сум")
        state.values["filial_id"] = branch_id
        _prepare_data(api, state, exchange=exchange)
        if exchange:
            _exchange_price(api, state["room_id"])
    return api


@allure.step("QQS filiali uchun ish zonasi, shtat, mijoz, ombor va narxlarni tekshirish")
def _prepare_data(api, state, *, exchange):
    room = _entity(api, state, "room", "anor/mrf/room_list:table", "room_id", "room",
                   name=PREFIX + "-room")
    state.values["room_id"] = room
    _staff(api, state)
    client = _entity(api, state, "natural_client", "anor/mr/person/natural_person_list:table",
                     "person_id", "client", first_name=PREFIX + "-client")
    price = _entity(api, state, "price_type_uzb", "anor/mkr/price_type_list:table", "price_type_id",
                    "price", name=PREFIX + "-price")
    sector = _entity(api, state, "sector", "anor/mr/sector_list:table", "sector_id", "sector",
                     name=PREFIX + "-sector")
    state.values["sector_id"] = sector
    for suffix in ("Base", "Swap"):
        product = _entity(api, state, "product", "anor/mr/product/inventory_list:table", "product_id",
                          suffix, name=PREFIX + "-" + suffix)
        _price(api, product, price)
        if exchange and suffix == "Swap":
            _exchange_stock(api, product)

    payment = "anor/mkr/payment_type_list"
    cash = ["name", "=", CASH]
    if not api.table(payment + ":table", ["payment_type_id"], filters=cash):
        row = api.one(payment + "+attach:table", ["payment_type_id"], filters=cash)
        api.call(payment + "+attach$attach", api.context(payment_type_id=[row["payment_type_id"]]))
    cash_id = api.one(payment + ":table", ["payment_type_id"], filters=cash)["payment_type_id"]
    warehouse = api.one("anor/mkw/warehouse_list:table", ["warehouse_id"], filters=["name", "=", WAREHOUSE])
    for kind, key, identity in (
        ("warehouse", "warehouse_id", warehouse["warehouse_id"]),
        ("payment_type", "payment_type_id", cash_id),
        ("natural_person", "person_id", client),
        ("price_type", "price_type_id", price),
    ):
        _attach(api, room, kind, key, positive_id(identity))
