"""Logistika / Import"""
import allure
import pytest

from tests.api.core.endpoints.logistics import logistics_import
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import today


pytestmark = pytest.mark.api_external


def run_logistics_import(api, qa_code):
    """1. Noma’lum transportga buyurtma biriktirilmaydi."""
    with allure.step("1 · Noma’lum transportga buyurtma biriktirilmaydi"):
        item = {"external_id": qa_code, "delivery_date": today(), "expeditor_code": qa_code,
                "van_code": qa_code, "deals": [{"deal_id": -1}]}
        api.expect_rejection(logistics_import, {"logistics": [item]},
                             reason=r"транспорт|van|экспедитор|expeditor|deal|заказ|машин")


case = method_case(
    run_logistics_import, "Logistika / Import",
    "NEG-01 · Noma’lum transportga buyurtma biriktirilmaydi",
    "https://api.greenwhite.uz/#/documents-logistics/logistics-import",
)


@case
def test_42_logistics_import(api, qa_code):
    run_logistics_import(api, qa_code)
