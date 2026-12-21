"""Qo'shimcha xarajat / Import · https://api.greenwhite.uz/#/documents-warehouse/extra-cost-import"""
import allure

from tests.api.core.public_client import accepted
from tests.api.business.extra_cost import cost_data, read_cost
from tests.api.methods.warehouse import extra_cost_import
from ..checks import marks


pytestmark = marks("Qo'shimcha xarajat / Import")


@allure.title("Qo'shimcha xarajat / Import · Xarajatga bir marta ruxsat beriladi")
def test_extra_cost_import(api, smartup):
    """1. Xarajatga bir marta ruxsat beriladi."""
    with allure.step("1 · Xarajatga bir marta ruxsat beriladi"):
        data, _ = cost_data(smartup)
        accepted(extra_cost_import(api, {"extra_cost": [data]}))
        identity, _ = read_cost(api, data)
        api.expect_rejection(extra_cost_import, {"extra_cost": [dict(data, extra_cost_id=identity)]},
                             reference=data["external_id"], reason=r"провед|posted|провест")
