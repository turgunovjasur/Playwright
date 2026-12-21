"""Aksiya / Eksport · https://api.greenwhite.uz/#/api-v2-sale/action-export"""
import allure

from tests.api.core.client import positive_id, require_fields
from tests.api.core.public_client import check
from tests.api.methods.campaigns import action_export
from ..checks import count_page, marks


pytestmark = marks("Aksiya / Eksport")


@allure.title("Aksiya / Eksport · Aksiyalar soni va birinchi sahifa mos")
def test_action_export(api):
    """1. Aksiyalar soni va birinchi sahifa mos."""
    with allure.step("1 · Aksiyalar soni va birinchi sahifa mos"):
        reply = action_export(api, {"limit": 1, "offset": 0})
        rows = count_page(reply, "actions", 1, ("action_id", "name", "state", "start_date", "end_date"))
        for row in rows:
            require_fields(row, state="A")
            positive_id(row["action_id"])
            check("Aksiya nomi", bool(row["name"]), True)
