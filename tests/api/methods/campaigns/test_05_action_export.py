"""Aksiya / Eksport"""
import allure
import pytest

from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints.campaigns import action_export
from tests.api.core.public_client import check
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import count_page


pytestmark = pytest.mark.api_external


def run_action_export(api):
    """1. Aksiyalar soni va birinchi sahifa mos."""
    with allure.step("1 · Aksiyalar soni va birinchi sahifa mos"):
        reply = action_export(api, {"limit": 1, "offset": 0})
        rows = count_page(reply, "actions", 1, ("action_id", "name", "state", "start_date", "end_date"))
        for row in rows:
            require_fields(row, state="A")
            positive_id(row["action_id"])
            check("Aksiya nomi", bool(row["name"]), True)


case = method_case(
    run_action_export, "Aksiya / Eksport",
    "POS-01 · Aksiyalar soni va birinchi sahifa mos",
    "https://api.greenwhite.uz/#/api-v2-sale/action-export",
)


@case
def test_05_action_export(api):
    run_action_export(api)
