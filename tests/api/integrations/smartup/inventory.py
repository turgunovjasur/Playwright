"""Cross-check one day's on-hand stock, free stock and the visible inventory card."""
from decimal import Decimal
from types import SimpleNamespace

import allure

from tests.api.client import APIError
from tests.regression.test_orders.helpers.flows.stock import read_stock

from .client import check, evidence, now


def warehouse_list(web):
    return web.table("anor/mkw/warehouse_list:table", ["warehouse_id", "name", "code", "state"],
                     filters=["state", "=", "A"])


def balances(external, warehouse=None, *, conditions=None):
    today = now().strftime("%d.%m.%Y")
    request = {"begin_date": today, "end_date": today}
    if warehouse is not None:
        request["warehouse_codes"] = [{"warehouse_code": warehouse["code"]}]
    if conditions:
        request["product_conditions"] = conditions
    rows = external.rows("anor/mxsx/mkw/balance$export", "balance", request)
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


def stock(external, warehouse, product):
    # The unfiltered classic export also counts goods in transit.
    total = quantity(balances(external, warehouse, conditions=["F", "B"]), warehouse, product)
    result = external.call("anor/api/v2/mkw/inventory_balance:export",
                           {"warehouse_code": warehouse["code"], "inventory_kind": "G"})
    check("V2 ombori", result["warehouse_code"], warehouse["code"])
    if not isinstance(result.get("balance"), list):
        raise APIError("V2 · balance ro‘yxati yo‘q")
    free = quantity(result["balance"], warehouse, product, v2=True)
    return total, free


def verify_web_stock(page, warehouse, product, total, free):
    observed = read_stock(SimpleNamespace(page=page), warehouse["name"], product_id=product["id"])
    check("Web · qoldiq", observed, {"physical": total, "booked": total - free, "available": free})
    evidence("Web · qoldiq tasdiqlandi", warehouse=warehouse["warehouse_id"], product=product["id"], **observed)


def run_inventory(smartup, open_web):
    state, external, web = smartup
    with allure.step("1 · Asosiy ombordagi setup tovari va kodli ombordagi tovarni aniqlash"):
        warehouses = {str(w["warehouse_id"]): w for w in warehouse_list(web)}
        main = warehouses[str(state["warehouse_id"])]
        product = {"id": state["product_id"], "code": state.payload("product")["code"]}
        rows = balances(external, conditions=["F", "B"])
        total = quantity(rows, main, product)
        if total <= 0:
            raise APIError("Asosiy omborda musbat nazorat qoldig‘i topilmadi")
        free = quantity(balances(external, conditions=["F"]), main, product)
        available = [r for r in rows if r.get("warehouse_code") and r["inventory_kind"] == "G"
                     and Decimal(str(r["quantity"])) > 0 and str(r["warehouse_id"]) in warehouses]
        if not available:
            raise APIError("V2 uchun kodli omborda musbat nazorat tovari kerak")
        row = min(available, key=lambda r: (int(r["warehouse_id"]), int(r["product_id"])))
        coded = warehouses[str(row["warehouse_id"])]
        second = {"id": row["product_id"], "code": row["product_code"]}
    with allure.step("2 · Bitta ombor filtri va V2 erkin miqdorini mustaqil solishtirish"):
        physical, normal_free = stock(external, coded, second)
        check("Filtrlangan qoldiq", physical, quantity(rows, coded, second))
        check("Erkin qoldiq", normal_free, quantity(balances(external, coded, conditions=["F"]), coded, second))
        evidence("API · asosiy va kodli ombor", main=total, main_free=free, coded=physical, coded_free=normal_free)
    with allure.step("3 · Ikkala tovar kartasida jami, band va erkin miqdorlarni solishtirish"):
        page = open_web()
        verify_web_stock(page, main, product, total, free)
        verify_web_stock(page, coded, second, physical, normal_free)
