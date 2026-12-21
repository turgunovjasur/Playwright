"""Qaytarish / Eksport · https://api.greenwhite.uz/#/documents-sale/return-export"""
import allure

from tests.api.core.client import require_fields
from tests.api.core.public_client import import_one, one
from tests.api.methods import orders
from tests.api.methods.orders import return_export
from ..checks import marks


pytestmark = marks("Qaytarish / Eksport")


@allure.title("Qaytarish / Eksport · Qaytarim asl sotuvga bog‘liq")
def test_return_export(api, qa_return):
    """1. Qaytarim asl sotuvga bog‘liq."""
    with allure.step("1 · Qaytarim asl sotuvga bog‘liq"):
        import_one(api, orders.return_import, "return", qa_return)
        number = qa_return["external_id"]
        row = one(return_export(api, {"external_id": number}), "return", external_id=number, status="D")
        require_fields(row, order_deal_id=qa_return["order_deal_id"])
