"""API equivalent of UI setup step 18: Product UZS."""

import pytest

from tests.api.core.setup_reporting import api_setup_case
from tests.api.helpers.products import prepare_setup_product

pytestmark = pytest.mark.api_setup


def run_product(api_setup):
    """1 - Resolve the unit of measure
    2 - Create the product and verify its QA report group and subtype
    3 - Set the product price to 7000
    4 - Read back product fields and price
    """
    prepare_setup_product(api_setup, contract="product", product_key="product_id",
                          price_key="price_type_id_uzb", price=7000)


@api_setup_case
def test_18_product(api_setup):
    run_product(api_setup)
