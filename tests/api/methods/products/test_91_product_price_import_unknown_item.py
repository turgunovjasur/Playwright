"""TMQ narxi / Import"""
import allure
import pytest

from tests.shared.inventory_routes import INVENTORY_TABLE
from tests.api.core.client import require_fields
from tests.api.core.endpoints.products import product_price_import
from tests.api.core.public_client import check
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import verify_price
from tests.api.helpers.receipts import prepare


pytestmark = pytest.mark.api_external


def run_product_price_import_unknown_item(api, smartup, qa_code):
    """1. Mavjud bo‘lmagan mahsulotga narx yozilmaydi."""
    with allure.step("1 · Mavjud bo‘lmagan mahsulotga narx yozilmaydi"):
        state, _, setup = smartup
        _, _, goods, _ = prepare(smartup)
        price = state.payload("price_type_uzb")["code"]
        filters = ["code", "=", qa_code]
        table = INVENTORY_TABLE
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


case = method_case(
    run_product_price_import_unknown_item, "TMQ narxi / Import",
    "NEG-01 · Mavjud bo‘lmagan mahsulotga narx yozilmaydi",
    "https://api.greenwhite.uz/#/references/inventory-price-import",
)


@case
def test_91_product_price_import_unknown_item(api, smartup, qa_code):
    run_product_price_import_unknown_item(api, smartup, qa_code)
