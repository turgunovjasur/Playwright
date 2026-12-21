"""Buyurtma / Eksport · https://api.greenwhite.uz/#/documents-sale/order-export"""
import allure

from tests.api.core.public_client import check, records
from tests.api.methods.orders import order_export
from ..checks import assert_order, marks


pytestmark = marks("Buyurtma / Eksport")


@allure.title("Buyurtma / Eksport · ID filtri aynan bitta sotuvni qaytaradi")
def test_order_export_by_id(api, qa_order):
    """1. ID filtri aynan bitta sotuvni qaytaradi."""
    with allure.step("1 · ID filtri aynan bitta sotuvni qaytaradi"):
        prepared, sale, identity = qa_order
        reply = order_export(api, {"deal_id": identity})
        assert_order(reply, identity, sale["client"], prepared[2]["code"])


@allure.title("Buyurtma / Eksport · Noma’lum tashqi ID bo‘yicha bo‘sh ro‘yxat")
def test_order_export_unknown_id(api, qa_code):
    """1. Noma’lum tashqi ID bo‘yicha bo‘sh ro‘yxat."""
    with allure.step("1 · Noma’lum tashqi ID bo‘yicha bo‘sh ro‘yxat"):
        check("Buyurtmalar", records(order_export(api, {"external_id": qa_code}), "order"), [])
