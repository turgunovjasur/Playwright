"""Buyurtmaga markirovka kodlarini biriktirish · https://api.greenwhite.uz/#/documents-sale/order-attach-marking-codes"""
import allure

from tests.api.core.client import positive_id, require_fields
from tests.api.core import pending
from tests.api.core.public_client import accepted, check, import_one
from tests.api.methods import orders
from tests.api.methods.orders import order_attach_marking_codes
from tests.api.business.reservations import stocked_sale
from tests.api.business.sale import change_status, order_data, verify_order
from ..checks import marks
from ..marked_goods import claim_code, marked_order, order_markings, verify_marking


pytestmark = marks("Buyurtmaga markirovka kodlarini biriktirish")


def _request(identity, line, code):
    return {"deal_id": int(identity), "products": [{"product_unit_id": int(line), "marking_codes": [code]}]}


@pending.missing_order
@allure.title("Buyurtmaga markirovka kodlarini biriktirish · Mavjud bo‘lmagan buyurtmaga markirovka biriktirilmaydi")
def test_order_attach_marking_codes(api, qa_code):
    """1. Mavjud bo‘lmagan buyurtmaga markirovka biriktirilmaydi."""
    with allure.step("1 · Mavjud bo‘lmagan buyurtmaga markirovka biriktirilmaydi"):
        # A missing order may omit errors[].code. An HTTP 500 is still a failure.
        api.expect_rejection(order_attach_marking_codes, _request(-1, -1, qa_code), reference="-1",
                             allow_missing_reference=True,
                             reason=(r"(?:deal|order).*(?:not found|does not exist)|"
                                     r"(?:заказ|сделк).*не найден|buyurtma.*topilmadi|ORA-01403\b"))


@allure.title("Markirovka · Mavjud buyurtmaning noto‘g‘ri qatori rad etiladi")
def test_order_attach_marking_codes_unknown_line(api, smartup, qa_code):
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
            api.expect_rejection(order_attach_marking_codes, _request(identity, -1, qa_code),
                                 reference=identity, reason=r"ORA-01403|no data found|product.unit|строк[аи]|позици")
        with allure.step("3 · Rad etilgan amal statusni o‘zgartirmadi va kod yozmadi"):
            verify_order(api, prepared, sale, identity, "B#N", units=1)
            _, saved = order_markings(api, identity)
            require_fields(saved, product_unit_id=line)
            check("Noma’lum kod saqlanmagan", not saved.get("marking_codes"), True)
    finally:
        change_status(api, identity, "C")


@allure.title("Buyurtmaga markirovka kodlarini biriktirish · Aynan shu buyurtma qatoriga bitta QA kodi yoziladi")
def test_order_attach_marking_codes_attach(api, smartup):
    """1. QA buyurtmasini tekshirish. 2. Kod ulash. 3. Buyurtma va kodlar eksportini tekshirish."""
    with allure.step("1 · Markirovkali buyurtmada bitta bo‘sh qator bor"):
        identity, line, serial = marked_order(smartup)
    with allure.step("2 · Oldindan tayyorlangan bitta sinov kodini biriktirish"):
        claim_code(smartup[0], serial)
        accepted(order_attach_marking_codes(api, _request(identity, line, serial)), code=identity)
    with allure.step("3 · B#W holati hamda ikkala eksportda aynan shu qator va kod"):
        verify_marking(api, identity, line, serial)
