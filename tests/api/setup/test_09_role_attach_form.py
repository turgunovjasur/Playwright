"""API equivalent of UI setup step 09: Role Attach Form."""

import allure
import pytest

from tests.api.core.client import APIError
from tests.api.core.setup_reporting import api_setup_case


pytestmark = pytest.mark.api_setup


def run_role_attach_form(api_setup):
    """1 - Grant the Admin role access to all forms
    2 - Verify the available forms list is empty
    """
    s = api_setup
    with allure.step("1 - Grant the Admin role access to all forms"):
        api = s.admin()
        api.call("biruni/md/role_form_list$access_generate_all", {"role_id": s["role_id"], "generate": "Y"})
    with allure.step("2 - Verify the available forms list is empty"):
        rows = api.table("biruni/md/role_form_list:form_table", ["form"], data={"role_id": s["role_id"], "attached": "N"})
        if rows:
            raise APIError("Admin role still has unavailable forms")


@api_setup_case
def test_09_role_attach_form(api_setup):
    run_role_attach_form(api_setup)
