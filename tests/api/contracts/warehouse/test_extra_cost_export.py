"""Qo'shimcha xarajat / Eksport · https://api.greenwhite.uz/#/documents-warehouse/extra-cost-export"""
import allure

from tests.api.core.public_client import import_one, one, one_after_import
from tests.api.business.extra_cost import cost_data
from tests.api.methods import warehouse
from tests.api.methods.warehouse import extra_cost_export
from ..checks import marks


pytestmark = marks("Qo'shimcha xarajat / Eksport")


@allure.title("Qo'shimcha xarajat / Eksport · Xarajatning summasi va tovar qatori")
def test_extra_cost_export(api, smartup):
    """1. Xarajatning summasi va tovar qatori."""
    with allure.step("1 · Xarajatning summasi va tovar qatori"):
        data, _ = cost_data(smartup)
        import_one(api, warehouse.extra_cost_import, "extra_cost", data)
        filters = {"filial_code": data["filial_code"], "external_id": data["external_id"]}
        doc = one_after_import(api, extra_cost_export, "extra_cost", filters, amount=10000, posted="Y")
        one(doc, "extra_cost_items", quantity=10, amount=10000, product_code=data["extra_cost_items"][0]["product_code"])
