"""Tashrif / Eksport · https://api.greenwhite.uz/#/documents-sale/visit-export"""
import allure

from tests.api.core.client import positive_id
from tests.api.core.public_client import check, records
from tests.api.methods.visits import visit_export
from ..checks import marks, today_filter


pytestmark = marks("Tashrif / Eksport")


@allure.title("Tashrif / Eksport · Tashriflar bugungi sanaga tegishli")
def test_visit_export(api):
    """1. Tashriflar bugungi sanaga tegishli."""
    with allure.step("1 · Tashriflar bugungi sanaga tegishli"):
        filters = today_filter("visit_date")
        reply = visit_export(api, filters)
        for visit in records(reply, "visit", ("visit_headers",)):
            headers = records(visit, "visit_headers", ("visit_id", "visit_date"))
            check("Tashrif sarlavhasi", bool(headers), True)
            for header in headers:
                positive_id(header["visit_id"])
                check("Tashrif sanasi", header["visit_date"][:10], filters["begin_visit_date"])
