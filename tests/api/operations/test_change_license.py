"""Explicit, standalone ERP license assignment for named test users."""
import os
from pathlib import Path

import allure
import pytest

from scripts.api_setup_bridge import validate_api_baseline
from tests.api.helpers.license import license_admin, run_change_license

pytestmark = [pytest.mark.api_operation, allure.epic("API"), allure.feature("ERP litsenziyasi")]


@allure.title("ERP litsenziyasini berish, olish yoki boshqa foydalanuvchiga o‘tkazish")
def test_change_license():
    """1 - Select the source and/or target user. 2 - Apply and verify the assignment."""
    source = os.environ.get("LICENSE_FROM_USER_ID")
    target = os.environ.get("LICENSE_TO_USER_ID")
    if not source and not target:
        pytest.skip("LICENSE_FROM_USER_ID yoki LICENSE_TO_USER_ID kerak")
    baseline = validate_api_baseline(Path(__file__).resolve().parents[3], os.environ)
    with license_admin(baseline) as (api, license_id):
        run_change_license(api, license_id, source=source, target=target)
