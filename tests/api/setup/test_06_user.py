"""API equivalent of UI setup step 06: User."""

import allure
import pytest

from tests.api.core.setup_reporting import api_setup_case
from tests.api.helpers.operators import prepare_setup_operator, verify_setup_operator


pytestmark = pytest.mark.api_setup


def run_user(api_setup):
    """1 - Create a user linked to the person and staff
    2 - Verify user, staff and filial links
    """
    s = api_setup
    with allure.step("1 - Create a user linked to the person and staff"):
        api = s.admin()
        prepare_setup_operator(api, s)
    with allure.step("2 - Verify user, staff and filial links"):
        verify_setup_operator(api, s, branch=f"filial-pw{s.code}")


@api_setup_case
def test_06_user(api_setup):
    run_user(api_setup)
