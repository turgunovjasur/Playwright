"""Create one VAT fixture per testcase. Only retries can reuse its branch."""
from secrets import token_hex

import allure

from tests.shared.amounts import parse_amount
from tests.api.core.client import APIError, positive_id, require_fields
from tests.api.helpers.bank_account import currency_id
from tests.api.helpers.branches import (
    attach_branch_price_type, ensure_branch_entity, ensure_cash_payment, legal_person_types,
    verify_branch, warehouse_by_name,
)
from tests.api.helpers.operators import staff_role, verify_active_operator, verify_operator
from tests.api.helpers.prices import price_values, save_price
from tests.api.helpers.products import measure_id
from tests.api.helpers.rooms import ensure_room_member, room_rows
from tests.api.helpers.warehouse_rooms import ensure_minor_warehouse_type
from tests.runners.helpers.retry.reconcile import is_retry
from tests.test_orders.setup_cases.vat_stock import check_stock_role, prepare_stock


WAREHOUSE = "Основной склад"


def _staff(api, state, *, stock_role_id=None):
    """Use separate positions for the sales reference and warehouse postings."""
    # Use the same branch-scoped operator role as API setup 23/25.
    warehouse = stock_role_id is not None
    title = "Админ" if warehouse else "Торговый представитель"
    position = "stock" if warehouse else "staff"
    suffix = "keeper" if warehouse else "operator"
    role = staff_role(api, title)
    state.values["role_id"] = positive_id(role["role_id"])
    if warehouse:
        require_fields(role, role_id=stock_role_id)
        check_stock_role(api, stock_role_id)
    robot_name = f"{state.code}-{position}"
    robot = ensure_branch_entity(api, state, "robot", position, name=robot_name)
    current = api.model("anor/mrf/robot+edit", robot_id=robot)
    if ([str(row[0]) for row in current["roles"]] != [state["role_id"]]
            or [str(row[0]) for row in current["rooms"]] != [state["room_id"]]):
        raise APIError("QQS test shtatining roli yoki ish zonasi mos kelmadi")
    name = f"{state.code}-{suffix}"
    login = f"user-pw{state.code}" if warehouse else name.lower()
    if not current["person_id"]:
        person = ensure_branch_entity(api, state, "natural_person", suffix, first_name=name)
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
    user = verify_operator(api, person, login=login, person=name, staff=robot_name, branch=state["branch"])
    if warehouse:
        require_fields(user, role_names=title, is_log_in_allowed="Y")
        state.values["user_id"] = person
    return robot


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
        attach_branch_price_type(api, room, price_id)
        price = api.one(route + ":table", columns, filters=where)
        require_fields(price, price_type_id=price_id)
    elif len(matches) == 1:
        price = matches[0]
    else:
        raise APIError("QQS filialida «Обмен» narx turi takrorlangan")
    require_fields(price, name="Обмен", code=code)
    ensure_room_member(api, room, "price_type", positive_id(price["price_type_id"]))


def _price(api, product, price_type):
    prices = price_values(api, product, price_type)
    if not prices or prices in ([""], [None]):
        save_price(api, product, price_type, 1120)
        prices = price_values(api, product, price_type)
    if len(prices) != 1 or parse_amount(str(prices[0])) != 1120:
        raise APIError("QQSli test mahsulotining narxi 1 120 so‘m bo‘lishi kerak")


@allure.step("Test uchun 12% QQSli filialni yaratish va IDlarini tekshirish")
def prepare_vat_branch(state, baseline, *, exchange):
    head = state.admin(head_filial=True)
    verify_active_operator(head, baseline["user_id"], baseline["code"])
    branch = state["branch"]
    state.values["currency_id_uzb"] = currency_id(head, "860")
    table = "anor/mr/filial_list:table"
    query = ["name", "=", branch]
    rows = head.table(table, ["filial_id"], filters=query)
    if not rows:
        person_types = legal_person_types(head)
        owner = ensure_branch_entity(head, state, "legal_person", "org", name=branch + " QA",
                                     person_types=person_types)
        state.values["legal_person_id"] = owner
        result = state.send(head, "filial", name=branch, vat_enabled="Y", vat_percent="12")
        row = head.one(table, ["filial_id"], filters=query)
        require_fields(row, filial_id=positive_id(result["filial_id"]))
    elif len(rows) == 1 and is_retry():
        row = rows[0]
    else:
        raise APIError(f"{branch}: testga tegishli yagona filialni aniqlab bo‘lmadi")
    branch_id = positive_id(row["filial_id"])
    view = verify_branch(head, branch_id, name=branch, legal_person_code=state.code + "-org")
    if parse_amount(str(view.get("filial_vat_percent") or 0)) != 12:
        raise APIError(f"{branch}: QQS 12% bo‘lishi kerak")
    state.values["filial_id"] = branch_id
    api = head.use_filial(branch_id)
    return _prepare_data(api, state, baseline, exchange=exchange)


@allure.step("Ish zonasi, savdo vakili, mijoz, ombor va narxlarni tayyorlash")
def _prepare_data(api, state, baseline, *, exchange):
    prefix = state.code
    room = ensure_branch_entity(api, state, "room", "room", name=prefix + "-room")
    state.values["room_id"] = room
    staff = _staff(api, state)
    client = ensure_branch_entity(api, state, "natural_client", "client", first_name=prefix + "-client")
    price = ensure_branch_entity(api, state, "price_type_uzb", "price", name=prefix + "-price")
    sector = ensure_branch_entity(api, state, "sector", "sector", name=prefix + "-sector")
    state.values.update(sector_id=sector, measure_id=measure_id(api))
    products = {}
    for suffix in (("Base", "Swap") if exchange else ("Base",)):
        product = ensure_branch_entity(api, state, "product", suffix, name=prefix + "-" + suffix)
        _price(api, product, price)
        products[suffix] = product

    cash_id = ensure_cash_payment(api)["payment_type_id"]
    warehouse = warehouse_by_name(api, WAREHOUSE)
    require_fields(warehouse, state="A")
    warehouse_id = positive_id(warehouse["warehouse_id"])
    for kind, identity in (
        ("warehouse", warehouse_id), ("payment_type", cash_id),
        ("natural_person", client), ("price_type", price),
    ):
        ensure_room_member(api, room, kind, positive_id(identity))

    ids = {"Рабочая зона": room, "Штат": staff, "Клиент": client, "ИД типа цены": price,
           "ТМЦ": products["Base"], "Тип оплаты": cash_id, "Склад": warehouse_id}
    fixture = {"branch": state["branch"], "ids": {k: int(v) for k, v in ids.items()},
               "room": prefix + "-room", "client": prefix + "-client", "price_type": prefix + "-price",
               "goods": prefix + "-Base"}
    if exchange:
        _exchange_price(api, room)
        name = prefix + "-return"
        attached = room_rows(api, room, "warehouse", filters=["name", "=", name])
        if len(attached) > 1:
            raise APIError(f"{name}: bir nechta qaytarim ombori topildi")
        fixture.update(swap=prefix + "-Swap", return_name=name, return_warehouse=name if attached else None)
        if not attached:
            fixture["return_warehouse_type"] = ensure_minor_warehouse_type(api)
    state.values.update(warehouse_id=warehouse_id, product_id=products["Base"])
    _staff(api, state, stock_role_id=positive_id(baseline.get("role_id")))
    prepare_stock(api, state, baseline, products, WAREHOUSE)
    return fixture
