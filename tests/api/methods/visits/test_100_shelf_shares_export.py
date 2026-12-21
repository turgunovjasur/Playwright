"""Javon ulushlari / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.visits import shelf_shares_export
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import today_filter, visit_rows


pytestmark = pytest.mark.api_external


def run_shelf_shares_export(api):
    """1. Tokcha ulushlari tanlangan kun bilan cheklanadi."""
    with allure.step("1 · Tokcha ulushlari tanlangan kun bilan cheklanadi"):
        dates = today_filter("visit_date")
        reply = shelf_shares_export(api, dates)
        visit_rows(reply, "shelf_shares", "shelf_shares_data", dates["begin_visit_date"])


case = method_case(
    run_shelf_shares_export, "Javon ulushlari / Eksport",
    "POS-01 · Tokcha ulushlari tanlangan kun bilan cheklanadi",
    "https://api.greenwhite.uz/#/merchandising/shelf-shares-export",
)


@case
def test_100_shelf_shares_export(api):
    run_shelf_shares_export(api)
