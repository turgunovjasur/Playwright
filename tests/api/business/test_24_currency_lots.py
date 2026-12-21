"""API-24 · Bir tovarning so‘mdagi 7 va dollardagi 3 donasini ajratish"""
from datetime import datetime
from decimal import Decimal
from uuid import uuid4

import allure
import pytest

from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints import products, warehouse as wh
from tests.api.core.public_client import check, evidence, exported, now
from tests.api.core.reporting import business_case
from tests.api.helpers.currency_stock import producer_people
from tests.api.helpers.inventory import stock
from tests.api.helpers.receipts import create_goods
from tests.api.helpers.stocktaking import purchase_lots
from tests.api.helpers.warehouse_rooms import ensure_warehouses


pytestmark = pytest.mark.api_external


def as_price(value):
    return None if value in ("", None) else Decimal(value)


def currency_rows(external, warehouse, params):
    rows = external.rows(wh.balance_export_two, "balance", params)
    for row in rows:
        require_fields(row, warehouse_code=warehouse["code"], warehouse_id=warehouse["warehouse_id"],
                       date=params["begin_date"])
    return rows


def priced_lot(row):
    return (row["product_code"], row["card_code"], row["producer_code"], row["currency_code"],
            Decimal(row["quantity"]), Decimal(row["input_price"]), as_price(row["base_price"]),
            Decimal(row["input_price_base"]))


def run_currency_lots(smartup):
    """1. Ishlab chiqaruvchilar. 2. Xaridlar. 3. Partiyalar. 4. Filtr."""
    state, external, setup = smartup
    ref = "QA" + uuid4().hex[:12]
    with allure.step("1 · Ikki ishlab chiqaruvchi va nazorat tovari"):
        warehouse = ensure_warehouses(smartup)[0]
        producer, control = "S" + ref, "T" + ref
        vendors = producer_people(state, setup, (producer, control))
        first, second = [positive_id(x["person_id"]) for x in vendors]
        result = products.producer_import(external, {
            "producer": [{"person_code": code, "code": code, "state": "A"} for code in (producer, control)]
        })
        check("Ishlab chiqaruvchilar", sorted(x["code"] for x in result["successes"]), [producer, control])
        goods = create_goods(state, setup, "G" + ref, first, producer_id=first)
        other = create_goods(state, setup, "H" + ref, first, producer_id=second)
        for product, company in [(goods, producer), (other, control)]:
            view = setup.model("anor/mr/product/inventory_view", product_id=product["id"])
            require_fields(view, producer_name=company)
    with allure.step("2 · Bitta tovarning ikki xil partiyasi va alohida nazorat partiyasi"):
        uzs, usd, extra = ref + "U", ref + "D", ref + "C"
        first_id = purchase_lots(smartup, uzs, producer, warehouse, "860",
                                 [(goods, uzs, 7, 5000), (other, extra, 1, 2000)])
        second_id = purchase_lots(smartup, usd, producer, warehouse, "840", [(goods, usd, 3, 2)])
        check("Klassik va erkin qoldiq", stock(external, warehouse, goods), (10, 10))
    with allure.step("3 · Kirimlar va xariddagi bazaviy narx bilan har bir partiyani tekshirish"):
        day = now().strftime("%d.%m.%Y")
        receipts = external.rows(wh.input_export, "input", {"begin_input_date": day, "end_input_date": day})
        rates = setup.table("anor/mk/currency_view:currency_rates", ["rate_date", "rate"],
                          data={"currency_id": state["currency_id"]})
        usd_rate = max((datetime.strptime(r["rate_date"], "%d.%m.%Y").date(), Decimal(r["rate"]))
                       for r in rates if datetime.strptime(r["rate_date"], "%d.%m.%Y").date() <= now().date())[1]
        check("USD kursi musbat", usd_rate > 0, True)
        expected = []
        for lot, purchase_id, currency, units, price in [(uzs, first_id, "860", 7, 5000), (usd, second_id, "840", 3, 2)]:
            receipt = [line for r in receipts if r["warehouse_code"] == warehouse["code"] and r["status"] == "C"
                       for line in r["input_items"] if str(line["purchase_id"]) == purchase_id
                       and line["product_code"] == goods["code"]]
            check("Partiya kirimi", len(receipt), 1)
            require_fields(receipt[0], card_code=lot, quantity=units, price=price)
            purchase = exported(external, wh.purchase_export, "purchase", lot)
            line, = [r for r in purchase["purchase_items"] if r["card_code"] == lot]
            converted = price if currency == "860" else price * usd_rate
            expected.append((goods["code"], lot, producer, currency, units, price, as_price(line["base_price"]),
                             converted))
        params = {"filial_code": state["filial_legal_person_code"], "begin_date": day, "end_date": day,
                  "warehouse_codes": [{"warehouse_code": warehouse["code"]}], "product_conditions": ["F", "B"]}
        rows = currency_rows(external, warehouse, params)
        actual = [priced_lot(r) for r in rows if str(r["product_id"]) == goods["id"]]
        check("Valyutalar bo‘yicha partiyalar", sorted(actual), sorted(expected))
        controls = [r for r in rows if str(r["product_id"]) == other["id"]]
        check("Filtrdan avval boshqa ishlab chiqaruvchi bor", [r["producer_code"] for r in controls], [control])
        evidence("Partiyalar", product=goods["id"], lots=actual, control_product=other["id"])
    with allure.step("4 · Faqat bitta ishlab chiqaruvchi, boshqa mahsulot chiqmaydi"):
        filtered = currency_rows(external, warehouse, dict(params, producer_code=producer))
        check("Ishlab chiqaruvchi filtri", sorted(map(priced_lot, filtered)), sorted(expected))


case = business_case(
    run_currency_lots, "API-24 · Bir tovarning so‘mdagi 7 va dollardagi 3 donasini ajratish",
)


@case
def test_24_currency_lots(smartup):
    run_currency_lots(smartup)
