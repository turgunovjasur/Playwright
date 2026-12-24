"""Localized Smartup amount and quantity text."""
from decimal import Decimal
import re


def parse_amount(value):
    """Parse decimal commas and grouping whitespace, rejecting empty fields."""
    return Decimal(re.sub(r"\s+", "", str(value)).replace(",", "."))
