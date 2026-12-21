"""API-01 · Ombor qoldig‘i va erkin miqdorni ikki eksport bilan solishtirish"""
import allure
import pytest

from tests.api.core.client import APIError, positive_id, require_fields
from tests.api.core.public_client import check, evidence, read_after_import
from tests.api.core.qa_environment import require_qa_environment
from tests.api.core.reporting import business_case
from tests.api.helpers.inventory import balances, quantity, stock
from tests.api.helpers.warehouse_rooms import ensure_warehouses, warehouse_list


pytestmark = pytest.mark.api_external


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
    """1. Asosiy qoldiq. 2. Filtr va v2. 3. Band qoldiq."""
    state, external, setup = smartup
    with allure.step("1 · Asosiy ombordagi setup tovari va kodli ombordagi tovarni aniqlash"):
        warehouses = {str(w["warehouse_id"]): w for w in warehouse_list(setup)}
        main = warehouses[str(state["warehouse_id"])]
        coded_rows = ensure_warehouses(smartup, minimum=2, active=warehouses.values())
        attached = {str(w["warehouse_id"]): w for w in coded_rows}
        evidence("Ish zonasidagi kodli omborlar", ids=list(attached))
        product = {"id": state["product_id"], "code": state.payload("product")["code"]}
        # Always use this setup's own control document, including on a resumed run.
        coded, second = coded_rows[0], product
        seed_control(state, setup, coded)
        rows = read_after_import(
            lambda: balances(external, conditions=["F", "B"]),
            lambda snapshot: quantity(snapshot, coded, second) == 100 and quantity(snapshot, main, product) > 0,
        )
        check("Nazorat qoldig‘i", quantity(rows, coded, second), 100)
        total = quantity(rows, main, product)
        if total <= 0:
            raise APIError("Asosiy omborda musbat nazorat qoldig‘i topilmadi")
        free = quantity(balances(external, conditions=["F"]), main, product)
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


case = business_case(
    run_inventory, "API-01 · Ombor qoldig‘i va erkin miqdorni ikki eksport bilan solishtirish",
)


@case
def test_01_inventory_balance(smartup):
    run_inventory(smartup)
