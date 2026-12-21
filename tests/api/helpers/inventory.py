"""Cross-check one day's on-hand stock, free stock and booked quantities."""
from decimal import Decimal

from tests.api.core.client import APIError
from tests.api.core.endpoints import warehouse as wh
from tests.api.core.public_client import check, now, read_after_import


def balances(external, warehouse=None, *, conditions=None, currency_filial=None):
    today = now().strftime("%d.%m.%Y")
    request = {"begin_date": today, "end_date": today}
    if warehouse is not None:
        request["warehouse_codes"] = [{"warehouse_code": warehouse["code"]}]
    if conditions:
        request["product_conditions"] = conditions
    if currency_filial:
        request["filial_code"] = currency_filial
    method = wh.balance_export_two if currency_filial else wh.balance_export
    rows = external.rows(method, "balance", request)
    for row in rows:
        check("Qoldiq sanasi", row["date"], today)
        if warehouse:
            check("Qoldiq ombori", str(row["warehouse_id"]), str(warehouse["warehouse_id"]))
            check("Ombor kodi", row["warehouse_code"], warehouse["code"])
    return rows


def quantity(rows, warehouse, product, *, v2=False):
    total = Decimal(0)
    for row in rows:
        if not v2 and str(row["warehouse_id"]) != str(warehouse["warehouse_id"]):
            continue
        if str(row["product_id"]) == str(product["id"]):
            check("Tovar kodi", row["inventory_code" if v2 else "product_code"], product["code"])
            total += Decimal(str(row["quantity"]))
    return total


def stock(external, warehouse, product, *, currency_filial=None):
    # The unfiltered classic export also counts goods in transit.
    rows = balances(external, warehouse, conditions=["F", "B"], currency_filial=currency_filial)
    total = quantity(rows, warehouse, product)
    result = wh.inventory_balance_export(external,
                           {"warehouse_code": warehouse["code"], "inventory_kind": "G"})
    check("V2 ombori", result["warehouse_code"], warehouse["code"])
    if not isinstance(result.get("balance"), list):
        raise APIError("V2 · balance ro‘yxati yo‘q")
    free = quantity(result["balance"], warehouse, product, v2=True)
    return total, free


def check_stock_after_import(title, external, warehouse, product, expected, *, currency_filial=None):
    """Wait for both stock exports only after an accepted change."""
    actual = read_after_import(
        lambda: stock(external, warehouse, product, currency_filial=currency_filial),
        lambda result: result == expected,
    )
    check(title, actual, expected)
    return actual
