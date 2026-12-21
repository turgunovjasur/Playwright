"""API-20 · Ikki ombor orasida 4 dona ko‘chirish"""
import allure
import pytest

from tests.api.core.endpoints import warehouse as wh
from tests.api.core.public_client import check
from tests.api.core.reporting import business_case
from tests.api.helpers.warehouse_operations import movement_data, prepare_movement, save_movement, verify_pair


pytestmark = pytest.mark.api_external


def run_movement(smartup):
    """1–3. Kirim. 4. Qoralama. 5. Yakunlash. 6. Nol miqdor."""
    _, external, _ = smartup
    prepared, source, destination = prepare_movement(smartup)
    ref, _, goods, _ = prepared
    with allure.step("4 · Qoralamada A da 10 dona va B da 0 dona"):
        verify_pair(external, source, destination, goods, 10, 0)
        data = movement_data(prepared, destination)
        identity = save_movement(external, data)
        verify_pair(external, source, destination, goods, 10, 0)
    with allure.step("5 · Shu ID bilan yakunlanganda 6 va 4 dona qoladi"):
        check("Hujjat ID", save_movement(external, dict(data, status="C", movement_id=identity)), identity)
        verify_pair(external, source, destination, goods, 6, 4, posted=True)
    with allure.step("6 · Nol miqdorli alohida hujjat rad etiladi"):
        bad = dict(data, external_id=ref + "X", movement_number=ref + "X", status="C",
                   movement_items=[dict(data["movement_items"][0], external_id=ref + "XL", quantity="0")])
        external.expect_rejection(wh.movement_import, {"movement": [bad]},
                                  reference=bad["external_id"], reason=r"A02-24-087")
        verify_pair(external, source, destination, goods, 6, 4)


case = business_case(
    run_movement, "API-20 · Ikki ombor orasida 4 dona ko‘chirish",
)


@case
def test_20_warehouse_movement(smartup):
    run_movement(smartup)
