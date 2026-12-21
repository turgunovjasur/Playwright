"""Qo'shimcha xarajat / Import"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import extra_cost_import
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.extra_cost import cost_data, read_cost


pytestmark = pytest.mark.api_external


def run_extra_cost_import(api, smartup):
    """1. Xarajatga bir marta ruxsat beriladi."""
    with allure.step("1 · Xarajatga bir marta ruxsat beriladi"):
        data, _ = cost_data(smartup)
        accepted(extra_cost_import(api, {"extra_cost": [data]}))
        identity, _ = read_cost(api, data)
        api.expect_rejection(extra_cost_import, {"extra_cost": [dict(data, extra_cost_id=identity)]},
                             reference=data["external_id"], reason=r"провед|posted|провест")


case = method_case(
    run_extra_cost_import, "Qo'shimcha xarajat / Import",
    "POS-01 · Xarajatga bir marta ruxsat beriladi",
    "https://api.greenwhite.uz/#/documents-warehouse/extra-cost-import",
)


@case
def test_111_extra_cost_import(api, smartup):
    run_extra_cost_import(api, smartup)
