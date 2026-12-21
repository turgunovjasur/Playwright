"""Opening inventory documents. Callers decide when a save or post is safe."""
from tests.api.core.client import APIError, require_fields
from tests.api.core.state import CONTRACTS


BALANCES = "anor/mkw/init_balance/init_inventory_balance_list"
BALANCE_TABLE = BALANCES + ":table"
COLUMNS = ("balance_id", "balance_number", "warehouse_name", "currency_name", "posted")


def opening_balance(state, number, quantity, *, contract="init_balance_uzb", warehouse_id=None,
                    product_id=None, on_balance=None, card_code=None):
    """Use a separate lot for each regression delivery, retaining the template's currency and cost."""
    payload = state.payload(contract)
    payload["balance_number"] = number
    if warehouse_id is not None:
        payload["warehouse_id"] = warehouse_id
    item = payload["items"][0]
    item.update(quantity=str(quantity), card_code=number if card_code is None else card_code)
    if product_id is not None:
        item["product_id"] = product_id
    if on_balance is not None:
        item["on_balance"] = on_balance
    return payload


def save_balance(api, payload, *, contract="init_balance_uzb"):
    api.call(CONTRACTS[contract]["endpoint"], payload)


def balance_by_number(api, number):
    return api.one(BALANCE_TABLE, COLUMNS, filters=["balance_number", "=", number])


def find_balance(api, number, *, warehouse, currency):
    rows = api.table(BALANCE_TABLE, COLUMNS, filters=["balance_number", "=", number])
    if not rows:
        return None
    if len(rows) != 1:
        raise APIError(f"{number}: boshlang‘ich qoldiq hujjati takrorlangan")
    require_fields(rows[0], balance_number=number, warehouse_name=warehouse, currency_name=currency)
    return rows[0]


def balance_by_id(api, identity, *, columns=COLUMNS):
    return api.one(BALANCE_TABLE, columns, filters=["balance_id", "=", identity])


def post_balance(api, identity):
    api.call(BALANCES + ":post", {"balance_id": identity})


def post_and_verify(api, identity, *, number, warehouse, currency):
    post_balance(api, identity)
    row = balance_by_id(api, identity)
    require_fields(row, posted="Y", balance_number=number, warehouse_name=warehouse, currency_name=currency)
