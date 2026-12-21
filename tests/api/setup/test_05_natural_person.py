"""API equivalent of UI setup step 05: Natural Person."""

import pytest

from tests.api.core.setup_reporting import api_setup_case
from tests.api.helpers.operators import create_operator_person


pytestmark = pytest.mark.api_setup


def run_natural_person(api_setup):
    """1 - Create the natural person for the new user
    2 - Verify person name, code and state
    """
    create_operator_person(api_setup)


@api_setup_case
def test_05_natural_person(api_setup):
    run_natural_person(api_setup)
