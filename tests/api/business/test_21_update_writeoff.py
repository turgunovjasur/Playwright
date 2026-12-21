"""API-21 · Chiqim 2 dan 3 donaga yangilanganda 7 dona qoladi"""
from decimal import Decimal

import allure
import pytest

from tests.api.core.client import positive_id
from tests.api.core.endpoints import warehouse as wh
from tests.api.core.public_client import check, evidence, exported, import_one
from tests.api.core.reporting import business_case
from tests.api.helpers.invalid_documents import check_absent
from tests.api.helpers.inventory import check_stock_after_import, stock
from tests.api.helpers.warehouse_operations import writeoff_case


pytestmark = pytest.mark.api_external


def check_writeoff(external, data, amount):
    def updated(row):
        items = row["writeoff_items"]
        return len(items) != 1 or Decimal(items[0]["quantity"]) == amount

    doc = exported(external, wh.writeoff_export, "writeoff", data["external_id"], ready=updated)
    for field in ("warehouse_code", "reason_code", "currency_code", "writeoff_number", "status"):
        check(field, doc[field], data[field])
    check("Chiqim qatori", len(doc["writeoff_items"]), 1)
    item = doc["writeoff_items"][0]
    for key in ("product_code", "card_code", "inventory_kind"):
        check(key, item[key], data["writeoff_items"][0][key])
    check("Hisobdan chiqarildi", Decimal(item["quantity"]), amount)
    identity = positive_id(doc["writeoff_id"])
    evidence("Chiqim", id=identity, units=amount, lot=item["card_code"])
    return identity


def run_writeoff(smartup):
    """1–3. Kirim va sabab. 4–5. Chiqim va tahrir. 6. Xato tovar."""
    external = smartup[1]
    data, goods, warehouse = writeoff_case(smartup)
    ref = data["external_id"]
    line = data["writeoff_items"][0]
    with allure.step("4 · 2 dona hisobdan chiqarilganda 8 dona qoladi"):
        import_one(external, wh.writeoff_import, "writeoff", data)
        identity = check_writeoff(external, data, 2)
        check_stock_after_import("Dastlabki chiqim", external, warehouse, goods, (8, 8))
    with allure.step("5 · Shu ID da 2 dan 3 ga tahrirlanganda 7 dona qoladi"):
        line["quantity"] = "3"
        import_one(external, wh.writeoff_import, "writeoff", dict(data, writeoff_id=identity))
        check("Yagona chiqim", check_writeoff(external, data, 3), identity)
        check_stock_after_import("Tahrirdan keyin", external, warehouse, goods, (7, 7))
    with allure.step("6 · Noma’lum mahsulot bilan yangi hujjat rad etiladi"):
        bad = dict(data, external_id=ref + "X", writeoff_number=ref + "X",
                   writeoff_items=[dict(line, product_code="BAD" + ref, external_id=ref + "XL")])
        external.expect_rejection(wh.writeoff_import, {"writeoff": [bad]}, reference=bad["external_id"],
                                  reason=r"товар|номенклатур|ТМЦ|product|продукт")
        check_absent(external, wh.writeoff_export, "writeoff", bad["external_id"])
        check("Saqlangan chiqim", check_writeoff(external, data, 3), identity)
        check("Rad javobidan keyin", stock(external, warehouse, goods), (7, 7))


case = business_case(
    run_writeoff, "API-21 · Chiqim 2 dan 3 donaga yangilanganda 7 dona qoladi",
)


@case
def test_21_update_writeoff(smartup):
    run_writeoff(smartup)
