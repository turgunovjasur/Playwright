"""API equivalent of UI setup step 00: Company."""

import allure
import pytest

from tests.api.core.client import APIError
from tests.api.core.setup_reporting import api_setup_case


pytestmark = pytest.mark.api_setup


def run_company(api_setup):
    """1 - Require an observed company-create contract
    """
    with allure.step("1 - Require an observed company-create contract"):
        raise APIError(
            "COMPANY_CODE=1 is not supported by this captured API suite yet: "
            "the setup network trace used an existing company. Capture company_add:save "
            "and security requests with a working head account before enabling this mode."
        )


@api_setup_case
def test_00_company(api_setup):
    run_company(api_setup)
