"""Narx turi / Import"""
import allure
import pytest

from tests.api.core.endpoints.products import price_type_import
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_price_type_import(api, qa_code):
    """1. Yangi sotuv narxi turi so‘mda saqlanadi."""
    with allure.step("1 · Yangi sotuv narxi turi so‘mda saqlanadi"):
        item = {"code": qa_code, "name": qa_code, "short_name": qa_code, "price_type_kind": "S",
                "currency_code": "860", "with_card": "N", "state": "A"}
        accepted(price_type_import(api, {"price_type": [item]}), code=qa_code)


case = method_case(
    run_price_type_import, "Narx turi / Import",
    "POS-01 · Yangi sotuv narxi turi so‘mda saqlanadi",
    "https://api.greenwhite.uz/#/references/price-type-import",
)


@case
def test_83_price_type_import(api, qa_code):
    run_price_type_import(api, qa_code)
