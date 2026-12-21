"""Buyurtmaga markirovka kodlarini biriktirish"""
import allure
import pytest

from tests.api.core.endpoints.orders import order_attach_marking_codes
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.marked_goods import claim_code, marked_order, marking_request, verify_marking


pytestmark = pytest.mark.api_external


def run_order_attach_marking_codes_attach(api, smartup):
    """1. QA buyurtmasini tekshirish. 2. Kod ulash. 3. Buyurtma va kodlar eksportini tekshirish."""
    with allure.step("1 · Markirovkali buyurtmada bitta bo‘sh qator bor"):
        identity, line, serial = marked_order(smartup)
    with allure.step("2 · Oldindan tayyorlangan bitta sinov kodini biriktirish"):
        claim_code(smartup[0], serial)
        accepted(order_attach_marking_codes(api, marking_request(identity, line, serial)), code=identity)
    with allure.step("3 · B#W holati hamda ikkala eksportda aynan shu qator va kod"):
        verify_marking(api, identity, line, serial)


case = method_case(
    run_order_attach_marking_codes_attach, "Buyurtmaga markirovka kodlarini biriktirish",
    "POS-01 · Aynan shu buyurtma qatoriga bitta QA kodi yoziladi",
    "https://api.greenwhite.uz/#/documents-sale/order-attach-marking-codes",
)


@case
def test_50_order_attach_marking_codes_attach(api, smartup):
    run_order_attach_marking_codes_attach(api, smartup)
