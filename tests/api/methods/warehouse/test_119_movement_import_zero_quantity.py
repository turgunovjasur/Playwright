"""Ichki ko'chirish / Import"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import movement_import
from tests.api.core.reporting import method_case
from tests.api.helpers.warehouse_operations import movement_data, verify_pair


pytestmark = pytest.mark.api_external


def run_movement_import_zero_quantity(api, qa_movement):
    """1. Nol miqdorli ichki ko‘chirish rad etiladi."""
    with allure.step("1 · Nol miqdorli ichki ko‘chirish rad etiladi"):
        prepared, first, second = qa_movement
        data = movement_data(prepared, second, units=0)
        api.expect_rejection(movement_import, {"movement": [data]}, reference=data["external_id"], reason="A02-24-087")
        verify_pair(api, first, second, prepared[2], 10, 0)


case = method_case(
    run_movement_import_zero_quantity, "Ichki ko'chirish / Import",
    "NEG-01 · Nol miqdorli ichki ko‘chirish rad etiladi",
    "https://api.greenwhite.uz/#/documents-warehouse/internal-movement-import",
)


@case
def test_119_movement_import_zero_quantity(api, qa_movement):
    run_movement_import_zero_quantity(api, qa_movement)
