"""Buyurtma v3 / Eksport"""
import allure
import pytest

from tests.api.core import pending
from tests.api.core.endpoints.orders import order_v3_export
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import assert_order


pytestmark = pytest.mark.api_external


def run_order_v3_export_by_id(api, qa_order):
    """1. Ichki ID bilan sotuvni topish. 2. Tashqi ID bilan o‘sha sotuvni tekshirish."""
    with allure.step("1 · ID filtri aynan bitta sotuvni qaytaradi"):
        prepared, sale, identity = qa_order
        reply = order_v3_export(api, {"deal_id": identity})
        assert_order(reply, identity, sale["client"], prepared[2]["code"])
    with allure.step("2 · Xuddi shu sotuvni faqat tashqi ID bilan topish"):
        reply = order_v3_export(api, {"external_id": prepared[0]})
        assert_order(reply, identity, sale["client"], prepared[2]["code"])


case = method_case(
    run_order_v3_export_by_id, "Buyurtma v3 / Eksport",
    "POS-01 · Ichki va tashqi ID orqali aynan bitta sotuv qaytadi",
    "https://api.greenwhite.uz/#/api-v2-sale/order-v3-export",
    pending.order_v3_export,
)


@case
def test_56_order_v3_export_by_id(api, qa_order):
    run_order_v3_export_by_id(api, qa_order)
