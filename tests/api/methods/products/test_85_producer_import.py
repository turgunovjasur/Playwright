"""Ishlab chiqaruvchilar / Import"""
import allure
import pytest

from tests.api.core.endpoints.products import producer_import
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.catalog import producer_data


pytestmark = pytest.mark.api_external


def run_producer_import(api, qa_producer):
    """1. Alohida yuridik shaxs ishlab chiqaruvchi sifatida saqlanadi."""
    with allure.step("1 · Alohida yuridik shaxs ishlab chiqaruvchi sifatida saqlanadi"):
        reply = producer_import(api, {"producer": [producer_data(qa_producer)]})
        accepted(reply, code=qa_producer)


case = method_case(
    run_producer_import, "Ishlab chiqaruvchilar / Import",
    "POS-01 · Alohida yuridik shaxs ishlab chiqaruvchi sifatida saqlanadi",
    "https://api.greenwhite.uz/#/references/producers-import",
)


@case
def test_85_producer_import(api, qa_producer):
    run_producer_import(api, qa_producer)
