"""API equivalent of UI setup step 20: Natural Person For Client."""

import allure
import pytest

from tests.api.core.setup_reporting import api_setup_case
from tests.api.helpers.clients import create_client, verify_client, verify_person


pytestmark = pytest.mark.api_setup


def run_natural_person_for_client_1(api_setup):
    """1 - Create a natural person with the Client flag
    2 - Read back the natural person
    3 - Verify the person appears in the client list
    """
    s = api_setup
    with allure.step("1 - Create a natural person with the Client flag"):
        api = s.user()
        s.save_id("client_person_id", create_client(api, s.payload("natural_client")))
    with allure.step("2 - Read back the natural person"):
        verify_person(api, s["client_person_id"], name=f"natural_client-pw{s.code}", code=f"c_n_c_pw{s.code}")
    with allure.step("3 - Verify the person appears in the client list"):
        verify_client(api, s["client_person_id"], name=f"natural_client-pw{s.code}")


@api_setup_case
def test_20_natural_person_for_client_1(api_setup):
    run_natural_person_for_client_1(api_setup)
