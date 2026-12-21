"""Ishlab chiqaruvchilar / Eksport"""
import allure
import pytest

from tests.api.core.endpoints import products
from tests.api.core.endpoints.products import producer_export
from tests.api.core.public_client import accepted, one_after_import
from tests.api.core.reporting import method_case
from tests.api.helpers.catalog import producer_data


pytestmark = pytest.mark.api_external


def run_producer_export(api, qa_producer):
    """1. Ishlab chiqaruvchi aynan kontragent kodi bilan topiladi."""
    with allure.step("1 · Ishlab chiqaruvchi aynan kontragent kodi bilan topiladi"):
        item = producer_data(qa_producer)
        accepted(products.producer_import(api, {"producer": [item]}), code=qa_producer)
        one_after_import(api, producer_export, "producer", {"person_code": qa_producer}, **item)


case = method_case(
    run_producer_export, "Ishlab chiqaruvchilar / Eksport",
    "POS-01 · Ishlab chiqaruvchi aynan kontragent kodi bilan topiladi",
    "https://api.greenwhite.uz/#/references/producers-export",
)


@case
def test_84_producer_export(api, qa_producer):
    run_producer_export(api, qa_producer)
