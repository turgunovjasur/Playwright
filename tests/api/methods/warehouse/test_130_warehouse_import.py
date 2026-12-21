"""Ombor / Import"""
from uuid import uuid4

import allure
import pytest

from tests.api.core.endpoints.warehouse import warehouse_import
from tests.api.core.public_client import accepted, check
from tests.api.core.reporting import method_case
from tests.api.helpers.warehouse_rooms import read_warehouse, warehouse_data


pytestmark = pytest.mark.api_external


def run_warehouse_import(api, smartup):
    """1. Alohida QA omborini bir zonaga bog‘lash."""
    with allure.step("1 · Alohida QA omborini bir zonaga bog‘lash"):
        state, _, setup = smartup
        code = str(uuid4().int)[:15]
        data = warehouse_data(state, setup, code, "QA27-" + code, [state.payload("room")])
        accepted(warehouse_import(api, {"warehouse": [data]}), code=code)
        identity = read_warehouse(api, data, code=code)
        check("Asosiy ombor saqlandi", str(state["warehouse_id"]) != identity, True)


case = method_case(
    run_warehouse_import, "Ombor / Import",
    "POS-01 · Alohida QA omborini bir zonaga bog‘lash",
    "https://api.greenwhite.uz/#/documents-warehouse/warehouse-import",
)


@case
def test_130_warehouse_import(api, smartup):
    run_warehouse_import(api, smartup)
