"""Javon ulushlari / Eksport · https://api.greenwhite.uz/#/merchandising/shelf-shares-export"""
import allure

from tests.api.methods.visits import shelf_shares_export
from ..checks import marks, today_filter, visit_rows


pytestmark = marks("Javon ulushlari / Eksport")


@allure.title("Javon ulushlari / Eksport · Tokcha ulushlari tanlangan kun bilan cheklanadi")
def test_shelf_shares_export(api):
    """1. Tokcha ulushlari tanlangan kun bilan cheklanadi."""
    with allure.step("1 · Tokcha ulushlari tanlangan kun bilan cheklanadi"):
        dates = today_filter("visit_date")
        reply = shelf_shares_export(api, dates)
        visit_rows(reply, "shelf_shares", "shelf_shares_data", dates["begin_visit_date"])
