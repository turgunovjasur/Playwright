"""Buyurtmaga markirovka kodlarini biriktirish"""
import allure
import pytest

from tests.api.core import pending
from tests.api.core.endpoints.orders import order_attach_marking_codes
from tests.api.core.reporting import method_case
from tests.api.helpers.marked_goods import marking_request


pytestmark = pytest.mark.api_external


def run_order_attach_marking_codes(api, qa_code):
    """1. Mavjud bo‘lmagan buyurtmaga markirovka biriktirilmaydi."""
    with allure.step("1 · Mavjud bo‘lmagan buyurtmaga markirovka biriktirilmaydi"):
        # A missing order may omit errors[].code. An HTTP 500 is still a failure.
        api.expect_rejection(order_attach_marking_codes, marking_request(-1, -1, qa_code), reference="-1",
                             allow_missing_reference=True,
                             reason=(r"(?:deal|order).*(?:not found|does not exist)|"
                                     r"(?:заказ|сделк).*не найден|buyurtma.*topilmadi|ORA-01403\b"))


case = method_case(
    run_order_attach_marking_codes, "Buyurtmaga markirovka kodlarini biriktirish",
    "NEG-01 · Mavjud bo‘lmagan buyurtmaga markirovka biriktirilmaydi",
    "https://api.greenwhite.uz/#/documents-sale/order-attach-marking-codes",
    pending.missing_order,
)


@case
def test_48_order_attach_marking_codes(api, qa_code):
    run_order_attach_marking_codes(api, qa_code)
