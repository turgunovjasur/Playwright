"""Xarid / Import · https://api.greenwhite.uz/#/documents-warehouse/purchase-import"""
import allure

from tests.api.core.client import require_fields
from tests.api.core.public_client import accepted, check, exported
from tests.api.business.inventory import stock
from tests.api.methods import warehouse as wh
from tests.api.methods.warehouse import purchase_import
from tests.api.business.receipts import prepare, purchase_data, purchase_status
from ..checks import marks


pytestmark = marks("Xarid / Import")


@allure.title("Xarid / Import · Xarid omborsiz yuborilganda kirim bo‘lmaydi")
def test_purchase_import_no_input(api, smartup):
    """1. Xarid omborsiz yuborilganda kirim bo‘lmaydi."""
    with allure.step("1 · Xarid omborsiz yuborilganda kirim bo‘lmaydi"):
        ref, supplier, goods, warehouse = prepare(smartup)
        doc = purchase_data(ref, supplier, goods)
        with purchase_status(smartup[2]) as status:
            accepted(purchase_import(api, {"purchase": [dict(doc, status_code=status)]}))
        saved = exported(api, wh.purchase_export, "purchase", ref)
        require_fields(saved, supplier_code=supplier, posted="Y")
        check("Ombor", stock(api, warehouse, goods), (0, 0))


@allure.title("Xarid / Import · Noma’lum xarid statusi rad etiladi")
def test_purchase_import_bad_status(api, smartup, qa_code):
    """1. Noma’lum xarid statusi rad etiladi."""
    with allure.step("1 · Noma’lum xarid statusi rad etiladi"):
        ref, supplier, goods, _ = prepare(smartup)
        data = dict(purchase_data(ref, supplier, goods), status_code=qa_code)
        api.expect_rejection(purchase_import, {"purchase": [data]}, reference=ref, reason="A02-24-088")
