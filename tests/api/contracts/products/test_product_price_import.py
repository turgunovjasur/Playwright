"""TMQ narxi / Import · https://api.greenwhite.uz/#/references/inventory-price-import"""
import allure

from tests.api.core.client import require_fields
from tests.api.core.public_client import accepted, check
from tests.api.methods.products import product_price_import
from tests.api.business.receipts import prepare
from ..checks import marks, verify_price


pytestmark = marks("TMQ narxi / Import")


@allure.title("TMQ narxi / Import · Mavjud bo‘lmagan mahsulotga narx yozilmaydi")
def test_product_price_import_unknown_item(api, smartup, qa_code):
    """1. Mavjud bo‘lmagan mahsulotga narx yozilmaydi."""
    with allure.step("1 · Mavjud bo‘lmagan mahsulotga narx yozilmaydi"):
        state, _, setup = smartup
        _, _, goods, _ = prepare(smartup)
        price = state.payload("price_type_uzb")["code"]
        filters = ["code", "=", qa_code]
        table = "anor/mr/product/inventory_list:table"
        check("Noma’lum kod", setup.table(table, ["product_id"], filters=filters), [])
        rates = [{"price_type_code": price, "price": 12500}]
        items = [{"inventory_code": code, "price_type": rates} for code in (qa_code, goods["code"])]
        # The rows differ only in inventory_code. Require both the rejected code and the saved control.
        saved = api.expect_rejection(
            product_price_import, {"inventory": items}, reason=r"^ORA-01403: no data found$|inventory|номенклатур|товар|ТМЦ",
            reference=qa_code, accepted=1,
        )
        require_fields(saved[0], code=goods["code"])
        check("Mavjud bo‘lmagan mahsulot yaratilmagan", setup.table(table, ["product_id"], filters=filters), [])
        verify_price(api, price, goods["id"], 12500)


@allure.title("TMQ narxi / Import · Yangi mahsulot narxi eksportda mos keladi")
def test_product_price_import_save(api, smartup):
    """1. Yangi mahsulot narxi eksportda mos keladi."""
    with allure.step("1 · Yangi mahsulot narxi eksportda mos keladi"):
        state, _, _ = smartup
        _, _, goods, _ = prepare(smartup)
        price = state.payload("price_type_uzb")["code"]
        item = {"inventory_code": goods["code"], "price_type": [{"price_type_code": price, "price": 12500}]}
        accepted(product_price_import(api, {"inventory": [item]}), code=goods["code"])
        verify_price(api, price, goods["id"], 12500)
