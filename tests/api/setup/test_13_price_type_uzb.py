"""API equivalent of UI setup step 13: Price Type UZB."""

import pytest

from tests.api.core.setup_reporting import api_setup_case
from tests.api.helpers.prices import prepare_setup_price_type


pytestmark = pytest.mark.api_setup


def run_price_type_uzb(api_setup):
    """1 - Create the Price Type UZB price type and link it to the setup room
    2 - Verify the price type, currency and room
    """
    prepare_setup_price_type(api_setup, suffix="UZB", currency="UZS", currency_name="Узбекский сум")


@api_setup_case
def test_13_price_type_uzb(api_setup):
    run_price_type_uzb(api_setup)
