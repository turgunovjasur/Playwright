"""Planogrammalar / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.visits import planograms_export
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import today_filter, visit_rows


pytestmark = pytest.mark.api_external


def run_planograms_export(api):
    """1. Planogrammalar tanlangan kun bilan cheklanadi."""
    with allure.step("1 · Planogrammalar tanlangan kun bilan cheklanadi"):
        dates = today_filter("visit_date")
        reply = planograms_export(api, dates)
        visit_rows(reply, "planograms", "planogram_data", dates["begin_visit_date"])


case = method_case(
    run_planograms_export, "Planogrammalar / Eksport",
    "POS-01 · Planogrammalar tanlangan kun bilan cheklanadi",
    "https://api.greenwhite.uz/#/merchandising/planograms-export",
)


@case
def test_98_planograms_export(api):
    run_planograms_export(api)
