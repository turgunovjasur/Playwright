"""Narx yorliqlari / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.visits import price_tags_export
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import today_filter, visit_rows


pytestmark = pytest.mark.api_external


def run_price_tags_export(api):
    """1. Narx yorliqlari tanlangan kun bilan cheklanadi."""
    with allure.step("1 · Narx yorliqlari tanlangan kun bilan cheklanadi"):
        dates = today_filter("visit_date")
        reply = price_tags_export(api, dates)
        visit_rows(reply, "price_tags", "price_tag_data", dates["begin_visit_date"])


case = method_case(
    run_price_tags_export, "Narx yorliqlari / Eksport",
    "POS-01 · Narx yorliqlari tanlangan kun bilan cheklanadi",
    "https://api.greenwhite.uz/#/merchandising/price-tags-export",
)


@case
def test_99_price_tags_export(api):
    run_price_tags_export(api)
