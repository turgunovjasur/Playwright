"""TMQ / Import · https://api.greenwhite.uz/#/references/inventory-import"""
import allure

from tests.api.core.client import positive_id
from tests.api.core.public_client import accepted
from tests.api.methods.products import inventory_import
from ..catalog import imported_inventory, inventory_data, qa_measure
from ..checks import marks


pytestmark = marks("TMQ / Import")


@allure.title("TMQ / Import · Noma’lum o‘lchov birligi rad etiladi")
def test_inventory_import(api, api_state, qa_code):
    """1. Noma’lum o‘lchov birligi rad etiladi."""
    with allure.step("1 · Noma’lum o‘lchov birligi rad etiladi"):
        item = inventory_data(api_state, qa_code, "X" + qa_code[-8:])
        api.expect_rejection(inventory_import, {"inventory": [item]},
                             reason=r"measure|единиц|измерен|o.lchov", reference=qa_code)


@allure.title("TMQ / Import · Tovar o‘z o‘lchov birligida saqlanadi")
def test_inventory_import_save(api, smartup, qa_code):
    """1. Tovar o‘z o‘lchov birligida saqlanadi."""
    with allure.step("1 · Tovar o‘z o‘lchov birligida saqlanadi"):
        state, _, setup = smartup
        measure = qa_measure(state, setup, "I")
        item = inventory_data(state, qa_code, measure)
        accepted(inventory_import(api, {"inventory": [item]}), code=qa_code)
        saved = imported_inventory(api, qa_code, name=qa_code, measure_code=measure, state="A")
        positive_id(saved["product_id"])
