"""Cross-check one day's on-hand stock, free stock and booked quantities."""
from decimal import Decimal

import allure

from tests.api.client import APIError, positive_id, require_fields
from tests.api.qa_environment import require_qa_environment

from .methods import warehouse as wh
from .client import check, evidence, now
from .warehouse_rooms import ensure_warehouses, warehouse_list


def balances(external, warehouse=None, *, conditions=None, currency_filial=None):
    today = now().strftime("%d.%m.%Y")
    request = {"begin_date": today, "end_date": today}
    if warehouse is not None:
        request["warehouse_codes"] = [{"warehouse_code": warehouse["code"]}]
    if conditions:
        request["product_conditions"] = conditions
    if currency_filial:
        request["filial_code"] = currency_filial
    method = wh.balance_export_two if currency_filial else wh.balance_export
    rows = external.rows(method, "balance", request)
    for row in rows:
        check("Qoldiq sanasi", row["date"], today)
        if warehouse:
            check("Qoldiq ombori", str(row["warehouse_id"]), str(warehouse["warehouse_id"]))
            check("Ombor kodi", row["warehouse_code"], warehouse["code"])
    return rows


def quantity(rows, warehouse, product, *, v2=False):
    total = Decimal(0)
    for row in rows:
        if not v2 and str(row["warehouse_id"]) != str(warehouse["warehouse_id"]):
            continue
        if str(row["product_id"]) == str(product["id"]):
            check("Tovar kodi", row["inventory_code" if v2 else "product_code"], product["code"])
            total += Decimal(str(row["quantity"]))
    return total


def stock(external, warehouse, product, *, currency_filial=None):
    # The unfiltered classic export also counts goods in transit.
    rows = balances(external, warehouse, conditions=["F", "B"], currency_filial=currency_filial)
    total = quantity(rows, warehouse, product)
    result = wh.inventory_balance_export(external,
                           {"warehouse_code": warehouse["code"], "inventory_kind": "G"})
    check("V2 ombori", result["warehouse_code"], warehouse["code"])
    if not isinstance(result.get("balance"), list):
        raise APIError("V2 · balance ro‘yxati yo‘q")
    free = quantity(result["balance"], warehouse, product, v2=True)
    return total, free


def seed_control(state, setup, warehouse):
    """Give a fresh QA branch one control lot, independently of other test runs."""
    require_qa_environment(state)
    number = "QA01" + positive_id(warehouse["warehouse_id"])
    path = "anor/mkw/init_balance/init_inventory_balance_list"
    columns = ["balance_id", "posted", "warehouse_name"]
    filters = ["balance_number", "=", number]
    if not setup.table(path + ":table", columns, filters=filters):
        state.send(setup, "init_balance_uzb", warehouse_id=warehouse["warehouse_id"], balance_number=number)
        row = setup.one(path + ":table", columns, filters=filters)
        require_fields(row, posted="N", warehouse_name=warehouse["name"])
        setup.call(path + ":post", {"balance_id": positive_id(row["balance_id"])})
    saved = setup.one(path + ":table", columns, filters=filters)
    require_fields(saved, posted="Y", warehouse_name=warehouse["name"])
    evidence("Nazorat qoldig‘i", balance=saved["balance_id"], warehouse=warehouse["warehouse_id"])


def run_inventory(smartup):
    state, external, setup = smartup
    with allure.step("1 · Asosiy ombordagi setup tovari va kodli ombordagi tovarni aniqlash"):
        warehouses = {str(w["warehouse_id"]): w for w in warehouse_list(setup)}
        main = warehouses[str(state["warehouse_id"])]
        coded_rows = ensure_warehouses(smartup, minimum=2, active=warehouses.values())
        attached = {str(w["warehouse_id"]): w for w in coded_rows}
        evidence("Ish zonasidagi kodli omborlar", ids=list(attached))
        product = {"id": state["product_id"], "code": state.payload("product")["code"]}
        rows = balances(external, conditions=["F", "B"])
        total = quantity(rows, main, product)
        if total <= 0:
            raise APIError("Asosiy omborda musbat nazorat qoldig‘i topilmadi")
        free = quantity(balances(external, conditions=["F"]), main, product)
        available = [r for r in rows if r.get("warehouse_code") and r["inventory_kind"] == "G"
                     and Decimal(str(r["quantity"])) > 0 and str(r["warehouse_id"]) in attached]
        if available:
            row = min(available, key=lambda r: (int(r["warehouse_id"]), int(r["product_id"])))
            coded = attached[str(row["warehouse_id"])]
            second = {"id": row["product_id"], "code": row["product_code"]}
        else:
            coded, second = coded_rows[0], product
            seed_control(state, setup, coded)
            rows = balances(external, conditions=["F", "B"])
            check("Nazorat qoldig‘i", quantity(rows, coded, second), 100)
    with allure.step("2 · Bitta ombor filtri va V2 erkin miqdorini mustaqil solishtirish"):
        physical, normal_free = stock(external, coded, second)
        check("Filtrlangan qoldiq", physical, quantity(rows, coded, second))
        check("Erkin qoldiq", normal_free, quantity(balances(external, coded, conditions=["F"]), coded, second))
        evidence("API · asosiy va kodli ombor", main=total, main_free=free, coded=physical, coded_free=normal_free)
    with allure.step("3 · Band va erkin miqdor yig‘indisi jami qoldiqqa teng"):
        booked_rows = balances(external, conditions=["B"])
        for warehouse, item, physical, available in ((main, product, total, free), (coded, second, physical, normal_free)):
            booked = quantity(booked_rows, warehouse, item)
            check("Band va erkin miqdor", booked + available, physical)
