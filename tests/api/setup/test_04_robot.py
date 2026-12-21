"""API equivalent of UI setup step 04: Robot."""

import allure
import pytest

from tests.api.core.setup_reporting import api_setup_case
from tests.api.helpers.operators import prepare_staff, staff_role, verify_staff


pytestmark = pytest.mark.api_setup


def run_robot(api_setup):
    """1 - Resolve the Admin role
    2 - Create staff linked to the room and role
    3 - Read back staff, room and role
    """
    s = api_setup
    with allure.step("1 - Resolve the Admin role"):
        api = s.admin()
        role = staff_role(api)
        s.save_id("role_id", role["role_id"])
    with allure.step("2 - Create staff linked to the room and role"):
        prepare_staff(api, s)
    with allure.step("3 - Read back staff, room and role"):
        verify_staff(api, s, room=f"room-pw{s.code}", code=f"c_rb_pw{s.code}")


@api_setup_case
def test_04_robot(api_setup):
    run_robot(api_setup)
