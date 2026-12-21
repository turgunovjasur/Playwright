"""Ichki ko'chirish / Import"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import movement_import
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.warehouse_operations import movement_data, verify_pair


pytestmark = pytest.mark.api_external


def run_movement_import_complete(api, qa_movement):
    """1. Yakunlangan ko‘chirish 10 donani 6 va 4 ga ajratadi."""
    with allure.step("1 · Yakunlangan ko‘chirish 10 donani 6 va 4 ga ajratadi"):
        prepared, source, destination = qa_movement
        item = dict(movement_data(prepared, destination), status="C")
        accepted(movement_import(api, {"movement": [item]}))
        verify_pair(api, source, destination, prepared[2], 6, 4, posted=True)


case = method_case(
    run_movement_import_complete, "Ichki ko'chirish / Import",
    "POS-01 · Yakunlangan ko‘chirish 10 donani 6 va 4 ga ajratadi",
    "https://api.greenwhite.uz/#/documents-warehouse/internal-movement-import",
)


@case
def test_120_movement_import_complete(api, qa_movement):
    run_movement_import_complete(api, qa_movement)
