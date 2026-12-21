"""Ombor / Import · https://api.greenwhite.uz/#/documents-warehouse/warehouse-import"""
from uuid import uuid4

import allure

from tests.api.core.public_client import accepted, check
from tests.api.methods.warehouse import warehouse_import
from tests.api.business.warehouse_rooms import read_warehouse, warehouse_data
from ..checks import marks


pytestmark = marks("Ombor / Import")


@allure.title("Ombor / Import · Alohida QA omborini bir zonaga bog‘lash")
def test_warehouse_import(api, smartup):
    """1. Alohida QA omborini bir zonaga bog‘lash."""
    with allure.step("1 · Alohida QA omborini bir zonaga bog‘lash"):
        state, _, setup = smartup
        code = str(uuid4().int)[:15]
        data = warehouse_data(state, setup, code, "QA27-" + code, [state.payload("room")])
        accepted(warehouse_import(api, {"warehouse": [data]}), code=code)
        identity = read_warehouse(api, data, code=code)
        check("Asosiy ombor saqlandi", str(state["warehouse_id"]) != identity, True)
