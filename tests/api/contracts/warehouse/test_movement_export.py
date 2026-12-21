"""Ichki ko'chirish / Eksport · https://api.greenwhite.uz/#/documents-warehouse/internal-movement-export"""
import allure

from tests.api.core.public_client import one
from tests.api.methods.warehouse import movement_export
from tests.api.business.warehouse_operations import movement_data, save_movement
from ..checks import marks


pytestmark = marks("Ichki ko'chirish / Eksport")


@allure.title("Ichki ko'chirish / Eksport · Ichki ko‘chirishning qatorlari va omborlari mos")
def test_movement_export(api, qa_movement):
    """1. Ichki ko‘chirishning qatorlari va omborlari mos."""
    with allure.step("1 · Ichki ko‘chirishning qatorlari va omborlari mos"):
        prepared, first, second = qa_movement
        data = movement_data(prepared, second)
        identity = save_movement(api, data)
        row = one(movement_export(api, {"movement_id": identity}), "movement", movement_id=identity,
                  from_warehouse_code=first["code"], to_warehouse_code=second["code"])
        one(row, "movement_items", product_code=prepared[2]["code"], quantity=4)
