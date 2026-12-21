"""Tashrif / Eksport"""
import allure
import pytest

from tests.api.core.client import positive_id
from tests.api.core.endpoints.visits import visit_export
from tests.api.core.public_client import check, records
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import today_filter


pytestmark = pytest.mark.api_external


def run_visit_export(api):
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


case = method_case(
    run_visit_export, "Tashrif / Eksport",
    "POS-01 · Tashriflar bugungi sanaga tegishli",
    "https://api.greenwhite.uz/#/documents-sale/visit-export",
)


@case
def test_102_visit_export(api):
    run_visit_export(api)
