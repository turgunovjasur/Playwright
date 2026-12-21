"""Displeylar / Eksport · https://api.greenwhite.uz/#/merchandising/displays-export"""
import allure

from tests.api.methods.visits import displays_export
from ..checks import marks, today_filter, visit_rows


pytestmark = marks("Displeylar / Eksport")


@allure.title("Displeylar / Eksport · Vitrinalar tanlangan kun bilan cheklanadi")
def test_displays_export(api):
    """1. Vitrinalar tanlangan kun bilan cheklanadi."""
    with allure.step("1 · Vitrinalar tanlangan kun bilan cheklanadi"):
        dates = today_filter("visit_date")
        reply = displays_export(api, dates)
        visit_rows(reply, "displays", "display_data", dates["begin_visit_date"])
