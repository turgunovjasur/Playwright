"""Sale prices and their room-linked price types."""
from decimal import Decimal

import allure

from tests.api.core.client import APIError, positive_id, require_fields
from tests.api.helpers.rooms import room_rows


PRICE_ROUTE = "anor/mr/product/product_set_price"
PRICE_SAVE = PRICE_ROUTE + "$save"


def price_rows(api, product_id):
    return api.model(PRICE_ROUTE, product_id=product_id)["prices"]


def price_values(api, product_id, price_type_id):
    """Keep duplicates and blanks visible to the caller's retry checks."""
    return [row[5] for row in price_rows(api, product_id)
            if str(row[0]) == str(price_type_id) and str(row[3]) == "-1"]


def prices_by_card(api, product_id):
    return {(str(row[0]), str(row[3])): Decimal(str(row[5]))
            for row in price_rows(api, product_id) if row[5] not in (None, "")}


def prices_payload(product_id, prices):
    return {"product_id": product_id, "prices": [
        {"price_type_id": key, "card_id": "-1", "price": str(value)}
        for key, value in prices.items()
    ]}


def save_prices(api, product_id, prices):
    api.call(PRICE_SAVE, prices_payload(product_id, prices))


def save_price(api, product_id, price_type_id, price):
    save_prices(api, product_id, {price_type_id: price})


def verify_price(api, product_id, price_type_id, expected, *, message="Product selling price was not persisted"):
    values = price_values(api, product_id, price_type_id)
    if len(values) != 1 or Decimal(str(values[0])) != Decimal(str(expected)):
        raise APIError(message)


def create_price_type(api, state, *, contract="price_type_uzb", **fields):
    result = state.send(api, contract, **fields)
    return positive_id(result["price_type_id"])


def verify_price_type(api, identity, *, name, currency_name="Узбекский сум", **fields):
    model = api.model("anor/mkr/price_type_view", price_type_id=identity)
    require_fields(model, name=name, currency_name=currency_name, state="A", **fields)
    return model


def room_price_ids(api, room_id):
    rows = room_rows(api, room_id, "price_type", with_names=False)
    return {str(row["price_type_id"]) for row in rows}


def prepare_setup_price_type(state, *, suffix, currency, currency_name):
    key = "price_type_id_" + suffix.lower()
    with allure.step(f"1 - Create the Price Type {suffix} price type and link it to the setup room"):
        api = state.user()
        identity = create_price_type(api, state, contract="price_type_" + suffix.lower())
        state.save_id(key, identity)
    with allure.step("2 - Verify the price type, currency and room"):
        model = verify_price_type(api, state[key], name=f"Price Type {suffix}-pw{state.code}",
                                  currency_name=currency_name, price_type_kind_name="Цена продажи")
        if state[key] not in room_price_ids(api, state["room_id"]):
            raise APIError(f"{currency} price type is not attached to the setup room")
        state.save(**{"price_type_name_" + suffix: model["name"]})
