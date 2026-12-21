"""API-04 · Bitta xaridga bitta avtomatik kirim"""
import allure
import pytest

from tests.api.core.endpoints import warehouse as wh
from tests.api.core.public_client import check, now
from tests.api.core.reporting import business_case
from tests.api.helpers.inventory import check_stock_after_import, stock
from tests.api.helpers.receipts import prepare, purchase, verify_receipt


pytestmark = pytest.mark.api_external


def run_automatic_receipt(smartup):
    """1. Bo‘sh ombor qoldig‘i. 2. Xarid. 3. Kirim va qoldiq."""
    _, external, _ = smartup
    with allure.step("1 · Noyob tovarning qoldig‘i nol"):
        prepared = prepare(smartup)
        reference, supplier, product, warehouse = prepared
        check("Dastlabki qoldiq", stock(external, warehouse, product), (0, 0))
    with allure.step("2 · Ombor bilan bitta xarid yuborish"):
        source = purchase(smartup, reference, supplier, product, warehouse=warehouse)
    with allure.step("3 · Avtomatik kirim, uning xarid qatori va 50 000 so‘mni tekshirish"):
        day = now().strftime("%d.%m.%Y")
        rows = external.rows(wh.input_export, "input", {
            "begin_input_date": day, "end_input_date": day,
        })
        matches = [r for r in rows if any(str(i["purchase_id"]) == source[0] for i in r["input_items"])]
        check("Xaridga bog‘langan kirimlar", len(matches), 1)
        receipt = matches[0]
        verify_receipt(receipt, warehouse, product, source, 10)
        check_stock_after_import("Avtomatik kirimdan so‘ng", external, warehouse, product, (10, 10))


case = business_case(
    run_automatic_receipt, "API-04 · Bitta xaridga bitta avtomatik kirim",
)


@case
def test_04_automatic_receipt(smartup):
    run_automatic_receipt(smartup)
