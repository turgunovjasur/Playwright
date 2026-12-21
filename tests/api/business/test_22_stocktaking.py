"""API-22 · Uchta tovar sanog‘ida −1, +1 va 0 dona farq"""
from decimal import Decimal
from uuid import uuid4

import allure
import pytest

from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints import warehouse as wh
from tests.api.core.public_client import check, evidence, exported, import_one
from tests.api.core.reporting import business_case
from tests.api.helpers.invalid_documents import check_absent
from tests.api.helpers.inventory import balances, quantity
from tests.api.helpers.receipts import create_goods
from tests.api.helpers.stocktaking import purchase_lots, stocktaking_data
from tests.api.helpers.warehouse_operations import coded_reason
from tests.api.helpers.warehouse_rooms import ensure_warehouses


pytestmark = pytest.mark.api_external


def count_stock(external, warehouse, goods, expected):
    rows = balances(external, warehouse, conditions=["F", "B"])
    actual = [quantity(rows, warehouse, item) for item in goods]
    check("Uchta mahsulot qoldig‘i", actual, expected)
    evidence("Sanoq", quantities=actual)


def run_stocktaking(smartup):
    """1. Uch xil kirim. 2. Sanoq. 3–4. Miqdor xatolari."""
    state, external, setup = smartup
    ref = "QA" + uuid4().hex[:12]
    with allure.step("1 · Uchta yangi tovarni 10 donadan bitta omborga kirim qilish"):
        reason = coded_reason(state, setup, "stocktaking")
        warehouse = ensure_warehouses(smartup)[0]
        supplier = "S" + ref
        vendor = state.create_supplier(setup, supplier)
        goods = [create_goods(state, setup, "G" + ref + suffix, positive_id(vendor["person_id"])) for suffix in "ABC"]
        lots = [ref + suffix for suffix in "ABC"]
        purchase_lots(smartup, ref, supplier, warehouse, "860",
                      [(p, lot, 10, 5000) for p, lot in zip(goods, lots, strict=True)])
        count_stock(external, warehouse, goods, [10, 10, 10])
    with allure.step("2 · 9 dona sanash, 1 dona ortiqcha va 10 dona sanash"):
        lines = [{"product_code": p["code"], "inventory_kind": "G", "card_code": lot, "external_id": lot}
                 for p, lot in zip(goods, lots, strict=True)]
        items = [dict(lines[0], balance_quantity="9"), dict(lines[1], quantity="1", income_price="5000"),
                 dict(lines[2], balance_quantity="10")]
        data = stocktaking_data(ref, warehouse, reason, items)
        import_one(external, wh.stocktaking_import, "stocktaking", data)
        doc = exported(external, wh.stocktaking_export, "stocktaking", ref)
        identity = positive_id(doc["stocktaking_id"])
        require_fields(doc, status="P", stocktaking_number=ref, warehouse_code=warehouse["code"], reason_code=reason)
        saved = doc["stocktaking_items"]
        check("Eksportdagi satrlar", len(saved), 3)
        actual = {r["product_code"]: (Decimal(r["balance_quantity"]), Decimal(r["quantity"])) for r in saved}
        totals = [9, 11, 10]
        expected = {p["code"]: (10, q - 10) for p, q in zip(goods, totals, strict=True)}
        check("Hisobdagi miqdor va farq", actual, expected)
        evidence("Inventarizatsiya", id=identity, lines=actual)
        count_stock(external, warehouse, goods, totals)
    for index, variant in enumerate(({"quantity": "1", "balance_quantity": "10"}, {}), 3):
        with allure.step(f"{index} · Miqdor maydonlari soni {len(variant)} bo‘lsa hujjat rad etiladi"):
            bad_id = ref + "X" + str(index)
            bad = dict(data, external_id=bad_id, stocktaking_number=bad_id,
                       stocktaking_items=[dict(lines[0], external_id=bad_id + "L", **variant)])
            external.expect_rejection(wh.stocktaking_import, {"stocktaking": [bad]}, reference=bad_id,
                                      reason=r"количеств|кол-во|quantity|остаток|остатка")
            check_absent(external, wh.stocktaking_export, "stocktaking", bad_id)
            count_stock(external, warehouse, goods, totals)


case = business_case(
    run_stocktaking, "API-22 · Uchta tovar sanog‘ida −1, +1 va 0 dona farq",
)


@case
def test_22_stocktaking(smartup):
    run_stocktaking(smartup)
