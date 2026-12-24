"""API equivalent of UI setup step 11: Attach License."""

import allure
import pytest

from tests.api.helpers.license import read_license_users, read_licenses
from tests.api.core.client import APIError
from tests.api.core.setup_reporting import api_setup_case
from tests.test_setup.flow_setup.flow_license import license_policy_disabled

pytestmark = pytest.mark.api_setup


def run_attach_license(api_setup):
    """1 - Resolve the active ERP users license
    2 - Detach current users, matching the UI setup license step
    3 - Attach and verify the setup user
    """
    s = api_setup
    if license_policy_disabled():
        pytest.skip("Licensing policy is disabled for the new company")
    with allure.step("1 - Resolve the active ERP users license"):
        api = s.admin(head_filial=True)
        licenses = read_licenses(api, ["A", "P"], sort=["-created_on"])
        matches = [row for row in licenses if row["license_name"] == "ERP users"]
        if not matches:
            raise APIError("No active ERP users license found")
        # UI chooses the first ERP users row, newest purchase first.
        license_id = matches[0]["license_id"]
        purchased = s.values.get("purchased_license_id")
        if purchased and str(license_id) != str(purchased):
            raise APIError("Newest ERP users license differs from this run's verified purchase")
    with allure.step("2 - Detach current users, matching the UI setup license step"):
        attached = read_license_users(api, license_id, ["user_id", "name"])
        previous_users = [row["user_id"] for row in attached]
        if previous_users:
            api.call("biruni/kl/license_user_list$detach", {"license_id": license_id, "user_id": previous_users})
    with allure.step("3 - Attach and verify the setup user"):
        api.call("biruni/kl/license_user_list$attach", {"license_id": license_id, "user_id": s["user_id"]})
        actual = read_license_users(api, license_id, ["user_id"])
        if {str(row["user_id"]) for row in actual} != {str(s["user_id"])}:
            raise APIError("ERP users license was not assigned to the setup user")
        s.save_id("license_id", license_id)


@api_setup_case
def test_11_attach_license(api_setup):
    run_attach_license(api_setup)
