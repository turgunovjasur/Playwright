"""API equivalent of UI setup step 12: Change Password."""

import pytest

from tests.api.core.setup_reporting import api_setup_case
from tests.api.helpers.operators import change_initial_password


pytestmark = pytest.mark.api_setup


def run_change_password(api_setup):
    """1 - Login as the newly created user
    2 - Confirm the initial password through the observed endpoint
    3 - Authenticate again and verify access to the user dashboard
    """
    change_initial_password(api_setup)


@api_setup_case
def test_12_change_password(api_setup):
    run_change_password(api_setup)
