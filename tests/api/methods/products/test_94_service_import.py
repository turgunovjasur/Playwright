"""Xizmat / Import"""
import allure
import pytest

from tests.api.core.endpoints.products import service_import
from tests.api.core.reporting import method_case
from tests.api.helpers.catalog import product_data


pytestmark = pytest.mark.api_external


def run_service_import(api, qa_code):
    """1. Noma’lum o‘lchov birligi rad etiladi."""
    with allure.step("1 · Noma’lum o‘lchov birligi rad etiladi"):
        item = product_data(qa_code, "X" + qa_code[-8:])
        api.expect_rejection(service_import, {"service": [item]},
                             reason=r"measure|единиц|измерен|o.lchov", reference=qa_code)


case = method_case(
    run_service_import, "Xizmat / Import",
    "NEG-01 · Noma’lum o‘lchov birligi rad etiladi",
    "https://api.greenwhite.uz/#/references/service-import",
)


@case
def test_94_service_import(api, qa_code):
    run_service_import(api, qa_code)
