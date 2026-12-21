"""API-11 · Ikki ombor va sana chegaralari bo‘yicha qoldiq"""
from datetime import timedelta

import allure
import pytest

from tests.api.core.endpoints import warehouse as wh
from tests.api.core.public_client import check, evidence, now
from tests.api.core.reporting import business_case
from tests.api.helpers.inventory import quantity, stock
from tests.api.helpers.receipts import prepare, purchase, receive
from tests.api.helpers.warehouse_rooms import ensure_warehouses


pytestmark = pytest.mark.api_external


def check_period(external, warehouses, product, expected):
    today = now().date()

    def period(start, end):
        return {
            "warehouse_codes": [{"warehouse_code": w["code"]} for w in warehouses],
            "product_conditions": ["F", "B"],
            "begin_date": (today + timedelta(days=start)).strftime("%d.%m.%Y"),
            "end_date": (today + timedelta(days=end)).strftime("%d.%m.%Y"),
        }

    endpoint = wh.balance_export
    with allure.step("3 · 30 kun farq. Faqat bugungi 7 va 3 dona hisoblanadi"):
        request = period(-30, 0)
        rows = external.rows(endpoint, "balance", request)
        days = {(today - timedelta(days=i)).strftime("%d.%m.%Y") for i in range(31)}
        codes = {str(w["warehouse_id"]): w["code"] for w in warehouses}
        for row in rows:
            check("Sana oraliqda", row["date"] in days, True)
            check("Ombor filtrga mos", row["warehouse_code"], codes[str(row["warehouse_id"])])
        current = [r for r in rows if r["date"] == request["end_date"]]
        previous = [r for r in rows if r["date"] != request["end_date"]]
        totals = [quantity(current, w, product) for w in warehouses]
        check("Omborlar kesimida", totals, expected)
        check("Yangi tovar avvalgi kunlarda bo‘lmagan", [quantity(previous, w, product) for w in warehouses], [0, 0])
        check("Bugungi jami", sum(totals), 10)
        evidence("Davr", begin=request["begin_date"], end=request["end_date"], quantities=totals, total=10)
    with allure.step("4 · 31 kun farq va kelajak sana alohida rad etiladi"):
        external.expect_bad_request(endpoint, period(-31, 0), code="A02-24-074")
        external.expect_bad_request(endpoint, period(0, 1), code="A02-24-073")


def run_stock_periods(smartup):
    """1–2. Ikki ombor. 3. 30 kun farq. 4. Ikki rad javobi."""
    state, external, setup = smartup
    with allure.step("1 · Ikki omborda yangi tovar va bitta xarid"):
        warehouses = ensure_warehouses(smartup, minimum=2)[:2]
        reference, supplier, product, _ = prepare(smartup, warehouses=warehouses)
        source = purchase(smartup, reference, supplier, product)
        for warehouse in warehouses:
            check("Boshlang‘ich qoldiq", stock(external, warehouse, product), (0, 0))
    expected = [7, 3]
    with allure.step("2 · Bitta xaridni ikki omborga ajratish va har birini alohida so‘rash"):
        ids = [receive(external, w, product, source, f"{reference}R{i}", units)
               for i, (w, units) in enumerate(zip(warehouses, expected), 1)]
        check("Ikki kirim", len(set(ids)), 2)
        for warehouse, units in zip(warehouses, expected):
            check("Filtrlangan jami va erkin qoldiq", stock(external, warehouse, product), (units, units))
            evidence("Ombor filtri", warehouse=warehouse["warehouse_id"], units=units)
    check_period(external, warehouses, product, expected)


case = business_case(
    run_stock_periods, "API-11 · Ikki ombor va sana chegaralari bo‘yicha qoldiq",
)


@case
def test_11_stock_by_period(smartup):
    run_stock_periods(smartup)
