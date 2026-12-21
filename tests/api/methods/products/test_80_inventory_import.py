"""TMQ / Import"""
import allure
import pytest

from tests.api.core.endpoints.products import inventory_import
from tests.api.core.reporting import method_case
from tests.api.helpers.catalog import inventory_data


pytestmark = pytest.mark.api_external


def run_inventory_import(api, api_state, qa_code):
    """1. Noma’lum o‘lchov birligi rad etiladi."""
    with allure.step("1 · Noma’lum o‘lchov birligi rad etiladi"):
        item = inventory_data(api_state, qa_code, "X" + qa_code[-8:])
        api.expect_rejection(inventory_import, {"inventory": [item]},
                             reason=r"measure|единиц|измерен|o.lchov", reference=qa_code)


case = method_case(
    run_inventory_import, "TMQ / Import",
    "NEG-01 · Noma’lum o‘lchov birligi rad etiladi",
    "https://api.greenwhite.uz/#/references/inventory-import",
)


@case
def test_80_inventory_import(api, api_state, qa_code):
    run_inventory_import(api, api_state, qa_code)
