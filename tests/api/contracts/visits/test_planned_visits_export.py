"""Rejalashtirilgan tashriflar / Eksport · https://api.greenwhite.uz/#/merchandising/planned-visits-export"""
import allure

from tests.api.methods.visits import planned_visits_export
from ..checks import marks, today_filter, visit_rows


pytestmark = marks("Rejalashtirilgan tashriflar / Eksport")


@allure.title("Rejalashtirilgan tashriflar / Eksport · Rejali tashriflar tanlangan kun bilan cheklanadi")
def test_planned_visits_export(api):
    """1. Rejali tashriflar tanlangan kun bilan cheklanadi."""
    with allure.step("1 · Rejali tashriflar tanlangan kun bilan cheklanadi"):
        dates = today_filter("visit_date")
        reply = planned_visits_export(api, dates)
        visit_rows(reply, "planned_visits", None, dates["begin_visit_date"])
