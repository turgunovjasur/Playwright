"""Buyurtma v3 / Eksport · https://api.greenwhite.uz/#/api-v2-sale/order-v3-export"""
import allure

from tests.api.core import pending
from tests.api.methods.orders import order_v3_export
from ..checks import assert_order, marks


pytestmark = marks("Buyurtma v3 / Eksport")


@pending.order_v3_export
@allure.title("Buyurtma v3 / Eksport · Ichki va tashqi ID orqali aynan bitta sotuv qaytadi")
def test_order_v3_export_by_id(api, qa_order):
    """1. Ichki ID bilan sotuvni topish. 2. Tashqi ID bilan o‘sha sotuvni tekshirish."""
    with allure.step("1 · ID filtri aynan bitta sotuvni qaytaradi"):
        prepared, sale, identity = qa_order
        reply = order_v3_export(api, {"deal_id": identity})
        assert_order(reply, identity, sale["client"], prepared[2]["code"])
    with allure.step("2 · Xuddi shu sotuvni faqat tashqi ID bilan topish"):
        reply = order_v3_export(api, {"external_id": prepared[0]})
        assert_order(reply, identity, sale["client"], prepared[2]["code"])
