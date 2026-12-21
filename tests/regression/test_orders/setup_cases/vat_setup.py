"""Create one VAT fixture per testcase. Only retries can reuse its branch."""
from secrets import token_hex

import allure

from tests.api.core.client import APIError, positive_id, require_fields
from tests.regression.helpers.retry.reconcile import is_retry
from tests.regression.test_orders.helpers.discounts import parse_amount
from tests.regression.test_orders.setup_cases.vat_stock import check_stock_role, prepare_stock


CASH = "Наличные деньги"
WAREHOUSE = "Основной склад"
ROOM = "anor/mrf/room_attachment"


def _entity(api, state, contract, route, key, suffix, **fields):
    """Reuse only an exact code/name match. Read back newly created IDs."""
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


def _staff(api, state, *, stock_role_id=None):
    """Use separate positions for the sales reference and warehouse postings."""
    # Use the same branch-scoped operator role as API setup 23/25.
    warehouse = stock_role_id is not None
    title = "Админ" if warehouse else "Торговый представитель"
    position = "stock" if warehouse else "staff"
    suffix = "keeper" if warehouse else "operator"
    role = api.one("anor/mrf/robot+add:roles", ["role_id", "name"], filters=["name", "=", title])
    state.values["role_id"] = positive_id(role["role_id"])
    if warehouse:
        require_fields(role, role_id=stock_role_id)
        check_stock_role(api, stock_role_id)
    robot_name = f"{state.code}-{position}"
    robot = _entity(api, state, "robot", "anor/mrf/robot_list:table", "robot_id", position, name=robot_name)
    current = api.model("anor/mrf/robot+edit", robot_id=robot)
    if ([str(row[0]) for row in current["roles"]] != [state["role_id"]]
            or [str(row[0]) for row in current["rooms"]] != [state["room_id"]]):
        raise APIError("QQS test shtatining roli yoki ish zonasi mos kelmadi")
    name = f"{state.code}-{suffix}"
    login = f"user-pw{state.code}" if warehouse else name.lower()
    if not current["person_id"]:
        person = _entity(api, state, "natural_person", "anor/mr/person/natural_person_list:table",
                         "person_id", suffix, first_name=name)
        if api.table("anor/mr/user_list:table", ["user_id"], filters=["code", "=", name], data={}):
            raise APIError("QQS operatori mavjud, lekin test shtatiga bog‘lanmagan")
        state.values.update(user_person_id=person, robot_id=robot)
        # Only the warehouse operator logs in, using the configured QA password.
        password = {} if warehouse else {"password": "Qa9!" + token_hex(10)}
        result = state.send(api, "user", user_id=person, name=name, code=name, login=login, **password)
        current = api.model("anor/mrf/robot+edit", robot_id=robot)
        require_fields(current, person_id=person)
        require_fields(result, user_id=person)
    person = positive_id(current["person_id"])
    user = api.model("anor/mr/user_view", user_id=person)
    require_fields(user, login=login, state="A", person_name=name,
                   robot_names=robot_name, filial_names=state["branch"])
    if warehouse:
        require_fields(user, role_names=title, is_log_in_allowed="Y")
        state.values["user_id"] = person
    return robot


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


@allure.step("Test uchun 12% QQSli filialni yaratish va IDlarini tekshirish")
def prepare_vat_branch(state, baseline, *, exchange):
    head = state.admin(head_filial=True)
    if baseline.get("license_id"):
        owner = head.model("anor/mr/user_view", user_id=positive_id(baseline["user_id"]))
        require_fields(owner, login=f"user-pw{baseline['code']}", state="A")
    branch = state["branch"]
    currency = head.one("anor/mr/filial+add:currencies", ["currency_id"], filters=["code", "=", "860"])
    state.values["currency_id_uzb"] = positive_id(currency["currency_id"])
    table = "anor/mr/filial_list:table"
    query = ["name", "=", branch]
    rows = head.table(table, ["filial_id"], filters=query)
    if not rows:
        model = head.model("anor/mr/person/legal_person+add")
        owner = _entity(head, state, "legal_person", "anor/mr/person/legal_person_list:table",
                        "person_id", "org", name=branch + " QA",
                        person_types=[{"person_group_id": r[0]} for r in model.get("person_groups", [])])
        state.values["legal_person_id"] = owner
        result = state.send(head, "filial", name=branch, vat_enabled="Y", vat_percent="12")
        row = head.one(table, ["filial_id"], filters=query)
        require_fields(row, filial_id=positive_id(result["filial_id"]))
    elif len(rows) == 1 and is_retry():
        row = rows[0]
    else:
        raise APIError(f"{branch}: testga tegishli yagona filialni aniqlab bo‘lmadi")
    branch_id = positive_id(row["filial_id"])
    view = head.model("anor/mr/filial_view", filial_id=branch_id)
    require_fields(view, name=branch, legal_person_code=state.code + "-org", state="A",
                   base_currency_name="Узбекский сум")
    if parse_amount(str(view.get("filial_vat_percent") or 0)) != 12:
        raise APIError(f"{branch}: QQS 12% bo‘lishi kerak")
    state.values["filial_id"] = branch_id
    api = head.use_filial(branch_id)
    return _prepare_data(api, state, baseline, exchange=exchange)


@allure.step("Ish zonasi, savdo vakili, mijoz, ombor va narxlarni tayyorlash")
def _prepare_data(api, state, baseline, *, exchange):
    prefix = state.code
    room = _entity(api, state, "room", "anor/mrf/room_list:table", "room_id", "room", name=prefix + "-room")
    state.values["room_id"] = room
    staff = _staff(api, state)
    client = _entity(api, state, "natural_client", "anor/mr/person/natural_person_list:table",
                     "person_id", "client", first_name=prefix + "-client")
    price = _entity(api, state, "price_type_uzb", "anor/mkr/price_type_list:table", "price_type_id",
                    "price", name=prefix + "-price")
    sector = _entity(api, state, "sector", "anor/mr/sector_list:table", "sector_id", "sector",
                     name=prefix + "-sector")
    measure = api.one("anor/mr/product/inventory+add:measures", ["measure_id"], filters=["short_name", "=", "шт"])
    state.values.update(sector_id=sector, measure_id=positive_id(measure["measure_id"]))
    products = {}
    for suffix in (("Base", "Swap") if exchange else ("Base",)):
        product = _entity(api, state, "product", "anor/mr/product/inventory_list:table", "product_id",
                          suffix, name=prefix + "-" + suffix)
        _price(api, product, price)
        products[suffix] = product

    payment = "anor/mkr/payment_type_list"
    cash = ["name", "=", CASH]
    if not api.table(payment + ":table", ["payment_type_id"], filters=cash):
        row = api.one(payment + "+attach:table", ["payment_type_id"], filters=cash)
        api.call(payment + "+attach$attach", api.context(payment_type_id=[row["payment_type_id"]]))
    cash_id = api.one(payment + ":table", ["payment_type_id"], filters=cash)["payment_type_id"]
    # Each new filial comes with its own main warehouse.
    warehouse = api.one("anor/mkw/warehouse_list:table", ["warehouse_id", "state"], filters=["name", "=", WAREHOUSE])
    require_fields(warehouse, state="A")
    warehouse_id = positive_id(warehouse["warehouse_id"])
    for kind, key, identity in (
        ("warehouse", "warehouse_id", warehouse_id),
        ("payment_type", "payment_type_id", cash_id),
        ("natural_person", "person_id", client),
        ("price_type", "price_type_id", price),
    ):
        _attach(api, room, kind, key, positive_id(identity))

    ids = {"Рабочая зона": room, "Штат": staff, "Клиент": client, "ИД типа цены": price,
           "ТМЦ": products["Base"], "Тип оплаты": cash_id, "Склад": warehouse_id}
    fixture = {"branch": state["branch"], "ids": {k: int(v) for k, v in ids.items()},
               "room": prefix + "-room", "client": prefix + "-client", "price_type": prefix + "-price",
               "goods": prefix + "-Base"}
    if exchange:
        _exchange_price(api, room)
        name = prefix + "-return"
        attached = api.table(ROOM + ":table_warehouse", ["warehouse_id", "name"],
                             filters=["name", "=", name], data={"room_id": room, "attached": "Y"})
        if len(attached) > 1:
            raise APIError(f"{name}: bir nechta qaytarim ombori topildi")
        fixture.update(swap=prefix + "-Swap", return_name=name, return_warehouse=name if attached else None)
    state.values.update(warehouse_id=warehouse_id, product_id=products["Base"])
    _staff(api, state, stock_role_id=positive_id(baseline.get("role_id")))
    prepare_stock(api, state, baseline, products, WAREHOUSE)
    return fixture
