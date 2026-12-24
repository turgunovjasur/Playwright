"""Inventory preparation shared by API setup and business groups."""
import allure

from tests.shared.inventory_routes import INVENTORY_TABLE, read_product
from tests.api.core.client import APIError, positive_id, require_fields
from tests.api.core.state import CONTRACTS
from tests.api.helpers.prices import save_price, verify_price


def measure_id(api, short_name="шт", *, service=False):
    kind = "service" if service else "inventory"
    row = api.one(f"anor/mr/product/{kind}+add:measures", ["measure_id", "short_name"],
                  filters=["short_name", "=", short_name])
    return positive_id(row["measure_id"])


def create_product(api, payload, *, contract="product"):
    result = api.call(CONTRACTS[contract]["endpoint"], payload)
    return positive_id(result["product_id"])


def verify_product(api, product_id, *, name, code):
    view = read_product(api, product_id)
    require_fields(view, name=name, code=code, state="A")


def prepare_setup_product(state, *, contract, product_key, price_key, price):
    """Reuse a setup SKU by its exact code. Business runners have their own retry policy."""
    with allure.step("1 - Resolve the unit of measure"):
        api = state.user()
        state.save_id("measure_id", measure_id(api))
    with allure.step("2 - Create the product in the setup TMC set"):
        payload = state.payload(contract)
        existing = api.table(INVENTORY_TABLE, ["product_id", "name", "code"],
                             filters=["code", "=", payload["code"]])
        if len(existing) > 1:
            raise APIError("Setup product code is not unique")
        if existing:
            require_fields(existing[0], name=payload["name"], code=payload["code"])
            product_id = existing[0]["product_id"]
        else:
            product_id = create_product(api, payload, contract=contract)
        state.save_id(product_key, product_id)
    with allure.step(f"3 - Set the product price to {price}"):
        save_price(api, state[product_key], state[price_key], price)
    with allure.step("4 - Read back product fields and price"):
        verify_product(api, state[product_key], name=payload["name"], code=payload["code"])
        verify_price(api, state[product_key], state[price_key], price)
