"""Buyurtmaga markirovka kodlarini biriktirish"""
import allure
import pytest

from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints import orders
from tests.api.core.endpoints.orders import order_attach_marking_codes
from tests.api.core.public_client import check, import_one
from tests.api.core.reporting import method_case
from tests.api.helpers.marked_goods import marking_request, order_markings
from tests.api.helpers.reservations import stocked_sale
from tests.api.helpers.sale import change_status, order_data, verify_order


pytestmark = pytest.mark.api_external


def run_order_attach_marking_codes_unknown_line(api, smartup, qa_code):
    """1. QA buyurtmasi. 2. Boshqa qatorni rad qilish. 3. Holat va tarkibni qayta o‘qish."""
    with allure.step("1 · Bitta tovarli yangi buyurtma yaratish"):
        prepared, sale = stocked_sale(smartup)
        doc = order_data(prepared, sale, units=1, status="B#N")
        doc["marking_attaching_method"] = "O"
        identity = positive_id(import_one(api, orders.order_import, "order", doc)["deal_id"])
    try:
        with allure.step("2 · Mavjud buyurtmada product_unit_id=-1 ni rad qilish"):
            card, product = order_markings(api, identity)
            require_fields(card, status="B#N")
            if "marking_attaching_method" in card:
                require_fields(card, marking_attaching_method="O")
            line = positive_id(product["product_unit_id"])
            check("Boshlang‘ich qatorda kod yo‘q", not product.get("marking_codes"), True)
            api.expect_rejection(order_attach_marking_codes, marking_request(identity, -1, qa_code),
                                 reference=identity, reason=r"ORA-01403|no data found|product.unit|строк[аи]|позици")
        with allure.step("3 · Rad etilgan amal statusni o‘zgartirmadi va kod yozmadi"):
            verify_order(api, prepared, sale, identity, "B#N", units=1)
            _, saved = order_markings(api, identity)
            require_fields(saved, product_unit_id=line)
            check("Noma’lum kod saqlanmagan", not saved.get("marking_codes"), True)
    finally:
        change_status(api, identity, "C")


case = method_case(
    run_order_attach_marking_codes_unknown_line, "Buyurtmaga markirovka kodlarini biriktirish",
    "NEG-02 · Mavjud buyurtmaning noto‘g‘ri qatori rad etiladi",
    "https://api.greenwhite.uz/#/documents-sale/order-attach-marking-codes",
)


@case
def test_49_order_attach_marking_codes_unknown_line(api, smartup, qa_code):
    run_order_attach_marking_codes_unknown_line(api, smartup, qa_code)
