"""Rejalashtirilgan tashriflar / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.visits import planned_visits_export
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import today_filter, visit_rows


pytestmark = pytest.mark.api_external


def run_planned_visits_export(api):
    """1. Rejali tashriflar tanlangan kun bilan cheklanadi."""
    with allure.step("1 · Rejali tashriflar tanlangan kun bilan cheklanadi"):
        dates = today_filter("visit_date")
        reply = planned_visits_export(api, dates)
        visit_rows(reply, "planned_visits", None, dates["begin_visit_date"])


case = method_case(
    run_planned_visits_export, "Rejalashtirilgan tashriflar / Eksport",
    "POS-01 · Rejali tashriflar tanlangan kun bilan cheklanadi",
    "https://api.greenwhite.uz/#/merchandising/planned-visits-export",
)


@case
def test_97_planned_visits_export(api):
    run_planned_visits_export(api)
