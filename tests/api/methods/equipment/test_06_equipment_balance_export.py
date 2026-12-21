"""Uskunalar qoldig'i / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.equipment import equipment_balance_export
from tests.api.core.public_client import check, one
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import count_page
from tests.api.helpers.equipment_setup import equipment_enabled, prepare_equipment, seed_serial


pytestmark = pytest.mark.api_external


def run_equipment_balance_export(api, smartup, qa_code):
    """1. Uskuna qoldig‘i bitta seriya va egasi bilan qaytadi."""
    with allure.step("1 · Uskuna qoldig‘i bitta seriya va egasi bilan qaytadi"):
        state, _, setup = smartup
        with equipment_enabled(setup):
            warehouse, code, product, owner = prepare_equipment(smartup, qa_code)
            seed_serial(state, setup, qa_code, warehouse, owner, product)
            filters = {"offset": 0, "limit": 1, "filial_code": state["filial_legal_person_code"],
                       "product_codes": [{"product_code": code}]}
            reply = equipment_balance_export(api, filters)
            count_page(reply, "data", 1, ("equipment_name", "serial_number", "warehouse_name"))
            check("Filtrlangan uskuna soni", int(reply["count"]), 1)
            one(reply, "data", equipment_name=code, serial_number=qa_code, person_id=owner)


case = method_case(
    run_equipment_balance_export, "Uskunalar qoldig'i / Eksport",
    "POS-01 · Uskuna qoldig‘i bitta seriya va egasi bilan qaytadi",
    "https://api.greenwhite.uz/#/documents-equipment/equipment-balance-export",
)


@case
def test_06_equipment_balance_export(api, smartup, qa_code):
    run_equipment_balance_export(api, smartup, qa_code)
