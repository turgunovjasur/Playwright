"""API-05 · Buyurtmani bekor qilganda 4 dona tovarni bo‘shatish"""
import allure
import pytest

from tests.api.core.reporting import business_case
from tests.api.helpers.reservations import check_reservation, reserve_four, stocked_sale
from tests.api.helpers.sale import change_status


pytestmark = pytest.mark.api_external


def run_cancel(smartup):
    """1–3. Kirim. 4. Qoralama. 5. Band qilish. 6. Bekor qilish va qoldiq."""
    _, external, _ = smartup
    prepared, sale = stocked_sale(smartup)
    order_id = reserve_four(external, prepared, sale)
    with allure.step("6 · Bekor qilinganda hamma tovar bo‘shaydi, qarz qolmaydi"):
        change_status(external, order_id, "C")
        check_reservation(external, prepared, sale, order_id, "C", 0)


case = business_case(
    run_cancel, "API-05 · Buyurtmani bekor qilganda 4 dona tovarni bo‘shatish",
)


@case
def test_05_cancel_reserved_order(smartup):
    run_cancel(smartup)
