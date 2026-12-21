"""API equivalent of UI setup step 22: Warehouse."""

import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.setup_reporting import api_setup_case
from tests.api.helpers.branches import warehouse_by_name


pytestmark = pytest.mark.api_setup


def run_warehouse(api_setup):
    """1 - Resolve the main warehouse in the setup filial
    2 - Read back the active warehouse
    """
    s = api_setup
    with allure.step("1 - Resolve the main warehouse in the setup filial"):
        api = s.user()
        row = warehouse_by_name(api, "Основной склад")
        s.save_id("warehouse_id", row["warehouse_id"])
    with allure.step("2 - Read back the active warehouse"):
        view = api.model("anor/mkw/warehouse_view", warehouse_id=s["warehouse_id"])
        require_fields(view, name="Основной склад", state="A")


@api_setup_case
def test_22_warehouse(api_setup):
    run_warehouse(api_setup)
