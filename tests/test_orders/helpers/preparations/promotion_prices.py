"""Room payment, price and action setup shared by promotion suites."""
from decimal import Decimal
from tests.api.core.client import APIError, positive_id, require_fields
from tests.api.helpers.prices import create_price_type, prices_by_card, save_price, verify_price_type
from tests.api.helpers.rooms import room_rows
from tests.api.helpers.promotion import promotion_id, save_promotion, verify_promotion, verify_promotion_scope


def read_room_payments(api, room_id, names):
    rows = room_rows(api, room_id, "payment_type")
    result = {}
    for key, name in names.items():
        matches = [row for row in rows if row["name"] == name]
        if len(matches) != 1:
            raise APIError(f"Xonada yagona {name} to‘lov turi kerak")
        result[key] = {"id": positive_id(matches[0]["payment_type_id"]), "name": name}
    return result


def create_promotion_price(api, state, *, name, code, unit_price):
    identity = create_price_type(api, state, name=name, code=code)
    return {"id": identity, "name": name, "unit_price": str(unit_price)}


def verify_promotion_price(api, price, **fields):
    verify_price_type(api, price["id"], name=price["name"], **fields)


def set_product_price(api, product_id, price):
    save_price(api, product_id, price["id"], int(price["unit_price"]))


def prices_after_update(api, product_id, price, before):
    actual = prices_by_card(api, product_id)
    key = (price["id"], "-1")
    if actual.get(key) != Decimal(price["unit_price"]) or any(actual.get(k) != v for k, v in before.items()):
        raise APIError("Yangi narx saqlanmagan yoki mavjud narx o‘zgargan")
    return actual


def prepare_reward(payload, product_id, *, threshold, reward):
    condition = payload["conditions"][0]
    condition["rules"][0]["main_value"] = threshold
    condition["bonuses"][0]["products"][0].update(product_id=product_id, value=reward)


def save_action(api, contract, payload):
    save_promotion(api, contract, payload)
    return promotion_id(api, payload["name"])


def verify_action(api, identity, payload, *, forced, label):
    model = verify_promotion(api, identity, payload)
    require_fields(model, forced=forced, condition_operator=payload["condition_operator"])
    verify_promotion_scope(model, payload, label=label)
