"""Qo'shimcha xarajat / Eksport"""
import allure
import pytest

from tests.api.core.endpoints import warehouse
from tests.api.core.endpoints.warehouse import extra_cost_export
from tests.api.core.public_client import import_one, one, one_after_import
from tests.api.core.reporting import method_case
from tests.api.helpers.extra_cost import cost_data


pytestmark = pytest.mark.api_external


def run_extra_cost_export(api, smartup):
    """1. Xarajatning summasi va tovar qatori."""
    with allure.step("1 · Xarajatning summasi va tovar qatori"):
        data, _ = cost_data(smartup)
        import_one(api, warehouse.extra_cost_import, "extra_cost", data)
        filters = {"filial_code": data["filial_code"], "external_id": data["external_id"]}
        doc = one_after_import(api, extra_cost_export, "extra_cost", filters, amount=10000, posted="Y")
        one(doc, "extra_cost_items", quantity=10, amount=10000, product_code=data["extra_cost_items"][0]["product_code"])


case = method_case(
    run_extra_cost_export, "Qo'shimcha xarajat / Eksport",
    "POS-01 · Xarajatning summasi va tovar qatori",
    "https://api.greenwhite.uz/#/documents-warehouse/extra-cost-export",
)


@case
def test_110_extra_cost_export(api, smartup):
    run_extra_cost_export(api, smartup)
