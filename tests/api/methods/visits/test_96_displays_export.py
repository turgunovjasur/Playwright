"""Displeylar / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.visits import displays_export
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import today_filter, visit_rows


pytestmark = pytest.mark.api_external


def run_displays_export(api):
    """1. Vitrinalar tanlangan kun bilan cheklanadi."""
    with allure.step("1 · Vitrinalar tanlangan kun bilan cheklanadi"):
        dates = today_filter("visit_date")
        reply = displays_export(api, dates)
        visit_rows(reply, "displays", "display_data", dates["begin_visit_date"])


case = method_case(
    run_displays_export, "Displeylar / Eksport",
    "POS-01 · Vitrinalar tanlangan kun bilan cheklanadi",
    "https://api.greenwhite.uz/#/merchandising/displays-export",
)


@case
def test_96_displays_export(api):
    run_displays_export(api)
