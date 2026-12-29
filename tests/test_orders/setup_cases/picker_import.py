"""SCN-060. Bir guruhga tegishli narxlar, assortiment va ikki ombor."""
from contextlib import closing
from copy import deepcopy
from decimal import Decimal

import allure

from tests.api.core.client import positive_id, require_fields
from tests.api.helpers.prices import (
    create_price_type, prices_by_card, room_price_ids, save_prices, verify_price_type,
)
from tests.api.helpers.stock import find_balance, opening_balance, post_and_verify, save_balance
from tests.runners.helpers.retry.reconcile import exact_row
from tests.runners.helpers.retry.state import RetryBlocked, stable_uuid
from tests.test_orders.helpers.auth_recovery import ModuleSetupState
from tests.test_orders.helpers.flows.stock import read_stock

# None means that the SKU must not be offered at that price. Extra goods
# put the first price on two pages without relying on other groups' stock.
A, B, USD = "UZS1", "UZS2", "USD"
PRICES = {
    A: (1000, 3000, None, 6000, None) + (7000,) * 8,
    B: (2000, None, 5000, 7000, None) + (None,) * 8,
    USD: (1, 2, None, None, 5) + (None,) * 8,
}
STOCK = ((100, 50, 40, 60, 10) + (5,) * 8, (30, 20, 10, 0, 5) + (0,) * 8)
SKU_COUNT = len(STOCK[0])
# Keep an in-stock off-balance item for the missing-price import check.
OFF_BALANCE_SKU = SKU_COUNT - 1


def prepare_prices(baseline, catalog, workflow, directory):
    """1. Xonaga uchta narx turini biriktirish. 2. Barcha SKU narxlarini qayta o‘qish."""
    products = [catalog["goods"]] + [catalog[f"goods_{i}"] for i in range(2, SKU_COUNT + 1)]
    suffix = stable_uuid("picker-prices").hex[:10]
    ids, names = {}, {}
    with closing(ModuleSetupState(directory / "prices.json", deepcopy(baseline))) as state:
        api = state.user()
        for key in PRICES:
            code, name = f"pi-{key}-{suffix}", f"Pick {key} {suffix}"
            with allure.step(f"1. {name} narx turi va ish zonasini tekshirish"):
                row = exact_row(api, "anor/mkr/price_type_list:table", "price_type_id", "code", code)
                contract = "price_type_usa" if key == USD else "price_type_uzb"
                identity = positive_id(row["price_type_id"]) if row else create_price_type(
                    api, state, contract=contract, name=name, code=code,
                )
                currency = "Доллар США" if key == USD else "Узбекский сум"
                verify_price_type(api, identity, name=name, code=code, currency_name=currency)
                if identity not in room_price_ids(api, baseline["room_id"]):
                    raise RetryBlocked(f"{name} ish zonasiga biriktirilmagan")
                ids[key], names[key] = identity, name

        for index, product in enumerate(products):
            with allure.step(f"2. {product['code']} uchun narxlar va narxsiz turlarni tekshirish"):
                wanted = {ids[k]: v[index] for k, v in PRICES.items() if v[index] is not None}
                existing = _prices(api, product["id"], ids.values())
                if any(wanted.get(k) != v for k, v in existing.items()):
                    raise RetryBlocked(f"{product['code']} narxlari boshqa qiymatga o‘zgargan")
                if wanted.keys() - existing.keys():
                    save_prices(api, product["id"], {k: v for k, v in wanted.items() if k not in existing})
                actual = _prices(api, product["id"], ids.values())
                if actual != wanted:
                    raise AssertionError(f"{product['code']} narxlari {actual}, kutilgan {wanted}")
    workflow["picker_goods"] = products
    workflow["picker_prices"] = names


def _prices(api, product_id, ids):
    return {key: value for (key, card), value in prices_by_card(api, product_id).items()
            if key in ids and card == "-1"}


def prepare_stock(case, directory):
    """1. Har omborga alohida kirim. 2. Hujjat va asosiy SKU qoldig‘ini tasdiqlash."""
    products = case.workflow["picker_goods"]
    warehouses = case.workflow["two_warehouses"]["warehouses"]
    with closing(ModuleSetupState(directory / "stock.json", deepcopy(case.baseline))) as state:
        api = state.user()
        for location, quantities in zip(warehouses, STOCK, strict=True):
            name = location["name"]
            number = "PI" + stable_uuid(f"picker-{location['id']}").hex[:12]
            with allure.step(f"1. {name} omboriga sinov mahsulotlarini kirim qilish"):
                details = {"warehouse": name, "currency": "Узбекский сум"}
                saved = find_balance(api, number, **details)
                if saved is None:
                    payload = opening_balance(state, number, 1, warehouse_id=location["id"])
                    template = payload["items"][0]
                    payload["items"] = [
                        dict(template, product_id=product["id"], card_code=f"{number}{index}",
                             quantity=str(qty), on_balance="N" if index == OFF_BALANCE_SKU else "Y")
                        for index, (product, qty) in enumerate(zip(products, quantities, strict=True)) if qty
                    ]
                    save_balance(api, payload)
                    saved = find_balance(api, number, **details)
                if not saved:
                    raise RetryBlocked(f"{name} uchun {number} kirimi topilmadi")
                if saved["posted"] == "N":
                    post_and_verify(api, positive_id(saved["balance_id"]), number=number, **details)
                else:
                    require_fields(saved, posted="Y")
            with allure.step(f"2. {name} omborida erkin qoldiq {quantities[0]} dona"):
                actual = read_stock(case, name)
                case.check(name, {"physical": Decimal(quantities[0]), "available": Decimal(quantities[0]),
                                  "booked": Decimal(0)}, actual)
