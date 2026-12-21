"""Uskunalar qoldig'i / Eksport · https://api.greenwhite.uz/#/documents-equipment/equipment-balance-export"""
import allure

from tests.api.core.public_client import check, one
from tests.api.methods.equipment import equipment_balance_export
from ..checks import count_page, marks
from ..equipment_setup import equipment_enabled, prepare_equipment, seed_serial


pytestmark = marks("Uskunalar qoldig'i / Eksport")


@allure.title("Uskunalar qoldig'i / Eksport · Uskuna qoldig‘i bitta seriya va egasi bilan qaytadi")
def test_equipment_balance_export(api, smartup, qa_code):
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
