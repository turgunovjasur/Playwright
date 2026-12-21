"""Xarid / Import"""
import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints import warehouse as wh
from tests.api.core.endpoints.warehouse import purchase_import
from tests.api.core.public_client import accepted, check, exported
from tests.api.core.reporting import method_case
from tests.api.helpers.inventory import stock
from tests.api.helpers.receipts import prepare, purchase_data, purchase_status


pytestmark = pytest.mark.api_external


def run_purchase_import_no_input(api, smartup):
    """1. Xarid omborsiz yuborilganda kirim bo‘lmaydi."""
    with allure.step("1 · Xarid omborsiz yuborilganda kirim bo‘lmaydi"):
        ref, supplier, goods, warehouse = prepare(smartup)
        doc = purchase_data(ref, supplier, goods)
        with purchase_status(smartup[2]) as status:
            accepted(purchase_import(api, {"purchase": [dict(doc, status_code=status)]}))
        saved = exported(api, wh.purchase_export, "purchase", ref)
        require_fields(saved, supplier_code=supplier, posted="Y")
        check("Ombor", stock(api, warehouse, goods), (0, 0))


case = method_case(
    run_purchase_import_no_input, "Xarid / Import",
    "POS-01 · Xarid omborsiz yuborilganda kirim bo‘lmaydi",
    "https://api.greenwhite.uz/#/documents-warehouse/purchase-import",
)


@case
def test_122_purchase_import_no_input(api, smartup):
    run_purchase_import_no_input(api, smartup)
