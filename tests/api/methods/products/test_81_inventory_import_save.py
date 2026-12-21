"""TMQ / Import"""
import allure
import pytest

from tests.api.core.client import positive_id
from tests.api.core.endpoints.products import inventory_import
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.catalog import imported_inventory, inventory_data, qa_measure


pytestmark = pytest.mark.api_external


def run_inventory_import_save(api, smartup, qa_code):
    """1. Tovar o‘z o‘lchov birligida saqlanadi."""
    with allure.step("1 · Tovar o‘z o‘lchov birligida saqlanadi"):
        state, _, setup = smartup
        measure = qa_measure(state, setup, "I")
        item = inventory_data(state, qa_code, measure)
        accepted(inventory_import(api, {"inventory": [item]}), code=qa_code)
        saved = imported_inventory(api, qa_code, name=qa_code, measure_code=measure, state="A")
        positive_id(saved["product_id"])


case = method_case(
    run_inventory_import_save, "TMQ / Import",
    "POS-01 · Tovar o‘z o‘lchov birligida saqlanadi",
    "https://api.greenwhite.uz/#/references/inventory-import",
)


@case
def test_81_inventory_import_save(api, smartup, qa_code):
    run_inventory_import_save(api, smartup, qa_code)
