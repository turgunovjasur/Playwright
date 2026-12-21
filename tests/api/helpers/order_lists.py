"""Cross-check order lists and their independently paged lines against saved cards."""
from decimal import Decimal


def product_tuple(line):
    return str(line["product_id"]), Decimal(line["order_quant"]), Decimal(line["product_price"])
