"""Xarid / Import"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import purchase_import
from tests.api.core.reporting import method_case
from tests.api.helpers.receipts import prepare, purchase_data


pytestmark = pytest.mark.api_external


def run_purchase_import_bad_status(api, smartup, qa_code):
    """1. Noma’lum xarid statusi rad etiladi."""
    with allure.step("1 · Noma’lum xarid statusi rad etiladi"):
        ref, supplier, goods, _ = prepare(smartup)
        data = dict(purchase_data(ref, supplier, goods), status_code=qa_code)
        api.expect_rejection(purchase_import, {"purchase": [data]}, reference=ref, reason="A02-24-088")


case = method_case(
    run_purchase_import_bad_status, "Xarid / Import",
    "NEG-01 · Noma’lum xarid statusi rad etiladi",
    "https://api.greenwhite.uz/#/documents-warehouse/purchase-import",
)


@case
def test_123_purchase_import_bad_status(api, smartup, qa_code):
    run_purchase_import_bad_status(api, smartup, qa_code)
