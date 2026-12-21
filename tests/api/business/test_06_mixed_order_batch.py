"""API-06 · Ikki buyurtmadan faqat yaroqli hujjatni saqlash"""
import allure
import pytest

from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints import orders
from tests.api.core.reporting import business_case
from tests.api.helpers.reservations import check_only_order, check_reservation, stocked_sale
from tests.api.helpers.sale import order_data


pytestmark = pytest.mark.api_external


def run_mixed_batch(smartup):
    """1–3. Kirim. 4. Ikki buyurtma. 5. Rad sababi va bitta bron."""
    _, external, _ = smartup
    prepared, sale = stocked_sale(smartup)
    reference, _, product, warehouse = prepared
    with allure.step("4 · Bir so‘rovda to‘g‘ri va mavjud bo‘lmagan tovarli buyurtmalar"):
        valid = order_data(prepared, sale, status="B#N")
        invalid = order_data(prepared, sale, number=reference + "X", status="B#N")
        missing = "BAD" + reference
        invalid["order_products"][0]["product_code"] = missing
        successes = external.expect_rejection(
            orders.order_import, {"order": [valid, invalid]}, reference=invalid["external_id"],
            reason=rf"(товар|продукт|ТМЦ|product|номенклатур).*{missing}", accepted=1,
        )
        require_fields(successes[0], external_id=reference)
        order_id = positive_id(successes[0]["deal_id"])
    with allure.step("5 · Faqat bitta buyurtma, 4 dona band va qarz yo‘q"):
        check_only_order(external, sale, order_id)
        check_reservation(external, prepared, sale, order_id, "B#N", 4)


case = business_case(
    run_mixed_batch, "API-06 · Ikki buyurtmadan faqat yaroqli hujjatni saqlash",
)


@case
def test_06_mixed_order_batch(smartup):
    run_mixed_batch(smartup)
