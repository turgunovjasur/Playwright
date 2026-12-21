"""Planogrammalar / Eksport · https://api.greenwhite.uz/#/merchandising/planograms-export"""
import allure

from tests.api.methods.visits import planograms_export
from ..checks import marks, today_filter, visit_rows


pytestmark = marks("Planogrammalar / Eksport")


@allure.title("Planogrammalar / Eksport · Planogrammalar tanlangan kun bilan cheklanadi")
def test_planograms_export(api):
    """1. Planogrammalar tanlangan kun bilan cheklanadi."""
    with allure.step("1 · Planogrammalar tanlangan kun bilan cheklanadi"):
        dates = today_filter("visit_date")
        reply = planograms_export(api, dates)
        visit_rows(reply, "planograms", "planogram_data", dates["begin_visit_date"])
