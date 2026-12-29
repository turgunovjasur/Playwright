"""Inventory preparation shared by API setup and business groups."""
from contextlib import closing

import allure

from tests.api.core.endpoints import products
from tests.api.core.public_client import ExternalAPI
from tests.api.core.qa_environment import qa_environment
from tests.api.core.state import send_contract
from tests.shared.inventory_routes import INVENTORY_TABLE, read_product
from tests.api.core.client import APIError, positive_id, require_fields
from tests.api.helpers.catalog import imported_inventory, read_group, save_group
from tests.api.helpers.prices import save_price, verify_price


def measure_id(api, short_name="шт", *, service=False):
    kind = "service" if service else "inventory"
    row = api.one(f"anor/mr/product/{kind}+add:measures", ["measure_id", "short_name"],
                  filters=["short_name", "=", short_name])
    return positive_id(row["measure_id"])


def create_product(api, payload, *, contract="product"):
    result = send_contract(api, contract, payload)
    return positive_id(result["product_id"])


def verify_product(api, product_id, *, name, code):
    view = read_product(api, product_id)
    require_fields(view, name=name, code=code, state="A")


def _setup_product_group(state):
    """Share one product direction and subtype across the two setup currencies."""
    if not state.values.get("product_group_id"):
        name = f"RPT{state.code}"
        client = ExternalAPI(state)
        with closing(client.session):
            save_group(client, products.product_group_import, "product", name)
            group_id, type_id = read_group(client, products.product_group_export, "product", name)
        state.save(product_group_id=group_id, product_group_name=name, product_type_id=type_id)
    return {state["product_group_id"]: state["product_type_id"]}


def prepare_setup_product(state, *, contract, product_key, price_key, price):
    """Reuse a setup SKU by its exact code. Business runners have their own retry policy."""
    with allure.step("1 - Resolve the unit of measure"):
        api = state.user()
        state.save_id("measure_id", measure_id(api))
    with allure.step("2 - Mahsulotni setup to‘plami va QA hisobotlari guruhiga biriktirish"):
        payload = state.payload(contract)
        if qa_environment(state) is not None:
            payload["group_type_id"] = _setup_product_group(state)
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
        if payload["group_type_id"]:
            client = ExternalAPI(state)
            with closing(client.session):
                item = imported_inventory(client, payload["code"], product_id=state[product_key])
            if not any(str(g["group_id"]) == state["product_group_id"] and str(g["type_id"]) == state["product_type_id"] for g in item["groups"]):
                raise APIError(f"{contract}: mahsulot setup guruhi va turiga biriktirilmagan")
    with allure.step(f"3 - Set the product price to {price}"):
        save_price(api, state[product_key], state[price_key], price)
    with allure.step("4 - Read back product fields and price"):
        verify_product(api, state[product_key], name=payload["name"], code=payload["code"])
        verify_price(api, state[product_key], state[price_key], price)
