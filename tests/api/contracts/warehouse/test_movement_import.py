"""Ichki ko'chirish / Import · https://api.greenwhite.uz/#/documents-warehouse/internal-movement-import"""
import allure

from tests.api.core.public_client import accepted
from tests.api.methods.warehouse import movement_import
from tests.api.business.warehouse_operations import movement_data, verify_pair
from ..checks import marks


pytestmark = marks("Ichki ko'chirish / Import")


@allure.title("Ichki ko'chirish / Import · Nol miqdorli ichki ko‘chirish rad etiladi")
def test_movement_import_zero_quantity(api, qa_movement):
    """1. Nol miqdorli ichki ko‘chirish rad etiladi."""
    with allure.step("1 · Nol miqdorli ichki ko‘chirish rad etiladi"):
        prepared, first, second = qa_movement
        data = movement_data(prepared, second, units=0)
        api.expect_rejection(movement_import, {"movement": [data]}, reference=data["external_id"], reason="A02-24-087")
        verify_pair(api, first, second, prepared[2], 10, 0)


@allure.title("Ichki ko'chirish / Import · Yakunlangan ko‘chirish 10 donani 6 va 4 ga ajratadi")
def test_movement_import_complete(api, qa_movement):
    """1. Yakunlangan ko‘chirish 10 donani 6 va 4 ga ajratadi."""
    with allure.step("1 · Yakunlangan ko‘chirish 10 donani 6 va 4 ga ajratadi"):
        prepared, source, destination = qa_movement
        item = dict(movement_data(prepared, destination), status="C")
        accepted(movement_import(api, {"movement": [item]}))
        verify_pair(api, source, destination, prepared[2], 6, 4, posted=True)
