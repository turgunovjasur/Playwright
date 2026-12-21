"""API-07 · Bir statusni ikki marta yuborganda band miqdor o‘zgarmaydi"""
import allure
import pytest

from tests.api.core.reporting import business_case
from tests.api.helpers.reservations import check_only_order, check_reservation, reserve_four, stocked_sale
from tests.api.helpers.sale import change_status


pytestmark = pytest.mark.api_external


def run_repeat_status(smartup):
    """1–3. Kirim. 4–5. Band qilish. 6. Takroriy status."""
    _, external, _ = smartup
    prepared, sale = stocked_sale(smartup)
    order_id = reserve_four(external, prepared, sale)
    with allure.step("6 · «Новый» qayta yuborilganda ID va band miqdor saqlanadi"):
        check_only_order(external, sale, order_id)
        change_status(external, order_id, "B#N")
        check_only_order(external, sale, order_id)
        check_reservation(external, prepared, sale, order_id, "B#N", 4)


case = business_case(
    run_repeat_status, "API-07 · Bir statusni ikki marta yuborganda band miqdor o‘zgarmaydi",
)


@case
def test_07_repeat_order_status(smartup):
    run_repeat_status(smartup)
