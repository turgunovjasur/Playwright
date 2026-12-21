"""Ichki ko'chirish / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import movement_export
from tests.api.core.public_client import one
from tests.api.core.reporting import method_case
from tests.api.helpers.warehouse_operations import movement_data, save_movement


pytestmark = pytest.mark.api_external


def run_movement_export(api, qa_movement):
    """1. Ichki ko‘chirishning qatorlari va omborlari mos."""
    with allure.step("1 · Ichki ko‘chirishning qatorlari va omborlari mos"):
        prepared, first, second = qa_movement
        data = movement_data(prepared, second)
        identity = save_movement(api, data)
        row = one(movement_export(api, {"movement_id": identity}), "movement", movement_id=identity,
                  from_warehouse_code=first["code"], to_warehouse_code=second["code"])
        one(row, "movement_items", product_code=prepared[2]["code"], quantity=4)


case = method_case(
    run_movement_export, "Ichki ko'chirish / Eksport",
    "POS-01 · Ichki ko‘chirishning qatorlari va omborlari mos",
    "https://api.greenwhite.uz/#/documents-warehouse/internal-movement-export",
)


@case
def test_118_movement_export(api, qa_movement):
    run_movement_export(api, qa_movement)
