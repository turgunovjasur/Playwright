"""Markirovkani dezagregatsiya qilish"""
import allure
import pytest

from tests.api.core import pending
from tests.api.core.endpoints.warehouse import marking_disaggregation
from tests.api.core.reporting import method_case
from tests.api.helpers.warehouse_rooms import ensure_warehouses


pytestmark = pytest.mark.api_external


def run_marking_disaggregation(api, qa_code, smartup):
    """1. Noma’lum markirovkani ajratish rad etiladi."""
    with allure.step("1 · Noma’lum markirovkani ajratish rad etiladi"):
        source = ensure_warehouses(smartup)[0]
        item = {"warehouse_code": source["code"], "external_id": qa_code, "marking_codes": [qa_code]}
        api.expect_rejection(marking_disaggregation, {"disaggregation": [item]},
                             reason=r"коды? маркировки не найден|marking codes? (?:were |are )?not found|Raise_109",
                             reference=qa_code)


case = method_case(
    run_marking_disaggregation, "Markirovkani dezagregatsiya qilish",
    "NEG-01 · Noma’lum markirovkani ajratish rad etiladi",
    "https://api.greenwhite.uz/#/documents-warehouse/marking-disaggregation",
    pending.marking_disaggregation,
)


@case
def test_116_marking_disaggregation(api, qa_code, smartup):
    run_marking_disaggregation(api, qa_code, smartup)
