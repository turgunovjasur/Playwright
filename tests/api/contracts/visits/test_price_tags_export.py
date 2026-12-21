"""Narx yorliqlari / Eksport · https://api.greenwhite.uz/#/merchandising/price-tags-export"""
import allure

from tests.api.methods.visits import price_tags_export
from ..checks import marks, today_filter, visit_rows


pytestmark = marks("Narx yorliqlari / Eksport")


@allure.title("Narx yorliqlari / Eksport · Narx yorliqlari tanlangan kun bilan cheklanadi")
def test_price_tags_export(api):
    """1. Narx yorliqlari tanlangan kun bilan cheklanadi."""
    with allure.step("1 · Narx yorliqlari tanlangan kun bilan cheklanadi"):
        dates = today_filter("visit_date")
        reply = price_tags_export(api, dates)
        visit_rows(reply, "price_tags", "price_tag_data", dates["begin_visit_date"])
