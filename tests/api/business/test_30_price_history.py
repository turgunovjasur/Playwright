"""API-30 · Narx o‘zgargach eski sotuv 14 000, yangi sotuv 15 000 so‘m"""
from decimal import Decimal

import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints import products
from tests.api.core.public_client import accepted, check, evidence, read_after_import, records
from tests.api.core.reporting import business_case
from tests.api.helpers.payments import archived_order
from tests.api.helpers.reservations import stocked_sale
from tests.api.helpers.sale import verify_order


pytestmark = pytest.mark.api_external


RECOMMENDED_PRICE = 8000


def price_request(goods, code, price, **fields):
    entry = dict(price_type_code=code, price=price, **fields)
    return {"inventory": [{"inventory_code": goods["code"], "price_type": [entry]}]}


def set_price(api, goods, code, price, **fields):
    payload = price_request(goods, code, price, **fields)
    accepted(products.product_price_import(api, payload), code=goods["code"])


def read_prices(api, goods, code):
    reply = products.product_price_export(api, {"price_type_codes": [code]})
    found = []
    for row in records(reply, "inventory", ("product_id", "price_type")):
        if str(row["product_id"]) == goods["id"]:
            require_fields(row, inventory_code=goods["code"])
            for price in records(row, "price_type", ("price", "price_type_code")):
                require_fields(price, price_type_code=code)
                found.append(price)
    return found


def catalog_price(api, goods, code, expected):
    def amount(value):
        return None if value in (None, "") else Decimal(str(value))

    def read():
        values = read_prices(api, goods, code)
        evidence("Eksportdagi narx", product=goods["id"], values=values)
        return [(amount(row["price"]), amount(row.get("recommended_price"))) for row in values]

    # Setup already set 7 000. Only the pair distinguishes the import from the old row.
    prices = read_after_import(read, lambda rows: rows == [(expected, RECOMMENDED_PRICE)])
    check("Bitta amaldagi narx", len(prices), 1)
    price, recommended = prices[0]
    check("Sotuv narxi", price, expected)
    check("Tavsiya narxi", recommended, RECOMMENDED_PRICE)
    return price


def run_price_history(smartup):
    """1–3. Kirim. 4–6. Narx tarixi. 7–8. Ikkinchi narx va karta kodi."""
    state, api, _ = smartup
    prepared, sale = stocked_sale(smartup)
    ref, _, goods, _ = prepared
    code = sale["price"]
    with allure.step("4 · 7 000 so‘mlik katalog narxida 2 dona sotish"):
        set_price(api, goods, code, 7000, recommended_price=RECOMMENDED_PRICE)
        first = archived_order(api, prepared, sale, ref, 2, price=catalog_price(api, goods, code, 7000))
    with allure.step("5 · Faqat sotuv narxini yangilash va eksportdagi narxda sotish"):
        set_price(api, goods, code, 7500)
        second = archived_order(api, prepared, sale, ref + "B", 2, price=catalog_price(api, goods, code, 7500))
        check("Ikkita buyurtma", first != second, True)
    with allure.step("6 · Ikkala arxiv hujjatini qayta o‘qish"):
        verify_order(api, prepared, sale, first, "A", units=2, price=7000)
        verify_order(api, prepared, sale, second, "A", number=ref + "B", units=2, price=7500)
        evidence("Narx tarixi", first=first, second=second, original=14000, updated=15000, recommended=RECOMMENDED_PRICE)
    with allure.step("7 · Shu tovarning ikkinchi narxini o‘chirish birinchisiga ta’sir qilmaydi"):
        other = state.payload("price_type_usa")["code"]
        check("Narx turlari alohida", other != code, True)
        set_price(api, goods, other, 2)
        extra = read_after_import(lambda: read_prices(api, goods, other), bool)
        check("Ikkinchi narx", [Decimal(str(p["price"])) for p in extra], [2])
        set_price(api, goods, other, None)
        remaining = read_after_import(lambda: read_prices(api, goods, other), lambda rows: not rows)
        check("Ikkinchi narx o‘chirildi", remaining, [])
        catalog_price(api, goods, code, 7500)
    with allure.step("8 · Partiya bo‘yicha narxga karta kodi yuborilmasa yozilmaydi"):
        card = "P" + ref
        data = {"code": card, "name": card, "short_name": card, "price_type_kind": "S",
                "currency_code": "860", "with_card": "Y", "state": "A"}
        accepted(products.price_type_import(api, {"price_type": [data]}), code=card)
        api.expect_rejection(products.product_price_import, price_request(goods, card, 5000),
                             reference=goods["code"], reason=r"карт|парти|card|karta")
        check("Kartasiz narx yozilmadi", read_prices(api, goods, card), [])


case = business_case(
    run_price_history, "API-30 · Narx o‘zgargach eski sotuv 14 000, yangi sotuv 15 000 so‘m",
)


@case
def test_30_price_history(smartup):
    run_price_history(smartup)
