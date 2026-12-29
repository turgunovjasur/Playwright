"""API equivalent of UI setup step 19: Product USD."""

import pytest

from tests.api.core.setup_reporting import api_setup_case
from tests.api.helpers.products import prepare_setup_product

pytestmark = pytest.mark.api_setup


def run_product_usa(api_setup):
    """1 - Resolve the unit of measure
    2 - Create the product and verify its QA report group and subtype
    3 - Set the product price to 1
    4 - Read back product fields and price
    """
    prepare_setup_product(api_setup, contract="product_usa", product_key="product_id_usa",
                          price_key="price_type_id_usa", price=1)


@api_setup_case
def test_19_product_usa(api_setup):
    run_product_usa(api_setup)
