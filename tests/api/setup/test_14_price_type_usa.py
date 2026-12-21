"""API equivalent of UI setup step 14: Price Type USA."""

import pytest

from tests.api.core.setup_reporting import api_setup_case
from tests.api.helpers.prices import prepare_setup_price_type


pytestmark = pytest.mark.api_setup


def run_price_type_usa(api_setup):
    """1 - Create the Price Type USA price type and link it to the setup room
    2 - Verify the price type, currency and room
    """
    prepare_setup_price_type(api_setup, suffix="USA", currency="USD", currency_name="Доллар США")


@api_setup_case
def test_14_price_type_usa(api_setup):
    run_price_type_usa(api_setup)
