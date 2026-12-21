"""API-23 · Transport xarajati va takroriy importni rad etish"""
from decimal import Decimal

import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints import warehouse as wh
from tests.api.core.public_client import check, evidence, exported, import_one
from tests.api.core.reporting import business_case
from tests.api.helpers.extra_cost import cost_data, read_cost


pytestmark = pytest.mark.api_external


def run_transport_cost(smartup):
    """1. Xarid. 2. Xarajat. 3. Bir donaga hisoblangan xarajat. 4. Takroriy import."""
    external = smartup[1]
    data, source = cost_data(smartup)
    ref = data["external_id"]
    with allure.step("2 · 10 000 so‘mlik xarajatni miqdor bo‘yicha o‘tkazish"):
        import_one(external, wh.extra_cost_import, "extra_cost", data)
        identity, number = read_cost(external, data)
        evidence("Xarajat", charge=identity, purchase=source, number=number, amount=10000)
    with allure.step("3 · Xarajatning birlikka to‘g‘ri keladigan qismi"):
        doc = exported(external, wh.purchase_export, "purchase", ref)
        require_fields(doc, purchase_id=source)
        line, = doc["purchase_items"]
        per_unit = Decimal(data["amount"]) / Decimal(line["quantity"])
        check("Bir donaga xarajat", per_unit, 1000)
        check("Kutilgan narx", Decimal(line["price"]) + per_unit, 6000)
    with allure.step("4 · Takroriy xarajat o‘tmaydi va eksportda bitta hujjat qoladi"):
        external.expect_rejection(wh.extra_cost_import, {"extra_cost": [dict(data, extra_cost_id=identity)]},
                                  reference=ref, reason=r"провед|posted|провест")
        check("Yagona xarajat", read_cost(external, data), (identity, number))


case = business_case(
    run_transport_cost, "API-23 · Transport xarajati va takroriy importni rad etish",
)


@case
def test_23_transport_cost(smartup):
    run_transport_cost(smartup)
