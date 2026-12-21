"""API-08 · Ikkinchi buyurtma ID si bilan to‘lov va mijozning jami qarzi"""
import allure
import pytest

from tests.api.core.public_client import check, evidence
from tests.api.core.reporting import business_case
from tests.api.helpers.inventory import stock
from tests.api.helpers.payments import archived_order, verify_cash_in
from tests.api.helpers.reservations import stocked_sale
from tests.api.helpers.sale import ledger, payment_box, record_payment, verify_order


pytestmark = pytest.mark.api_external


def run_targeted_payment(smartup):
    """1–3. Kirim. 4. Ikki qarz. 5. Aniq buyurtmaga to‘lov. 6. Qarz va to‘lov."""
    state, external, setup = smartup
    prepared, sale = stocked_sale(smartup)
    reference, _, product, warehouse = prepared
    with allure.step("4 · Bir mijozga 14 000 va 28 000 so‘mlik ikkita qarz yozish"):
        first = archived_order(external, prepared, sale, reference + "A", 2)
        ledger(external, sale["client"], 14000, 0, turnover=14000)
        second = archived_order(external, prepared, sale, reference + "B", 4)
        check("Ikki alohida buyurtma", len({first, second}), 2)
        ledger(external, sale["client"], 42000, 0, turnover=42000)
        check("Sotuvdan keyin", stock(external, warehouse, product), (4, 4))
    with allure.step("5 · Faqat ikkinchi ID bo‘yicha 10 000 so‘m to‘lash"):
        number = reference + "P"
        with payment_box(state, setup) as box:
            payment = record_payment(external, sale, second, number, box, 10000)
        ledger(external, sale["client"], 32000, 10000, turnover=42000)
        evidence("To‘lov", payment=payment, target=second, debt=32000)
    with allure.step("6 · Ikkala buyurtma va qabul qilingan summa"):
        verify_order(external, prepared, sale, first, "A", number=reference + "A", units=2)
        verify_order(external, prepared, sale, second, "A", number=reference + "B")
        verify_cash_in(external, number, payment, 10000)
        ledger(external, sale["client"], 32000, 10000, turnover=42000)


case = business_case(
    run_targeted_payment, "API-08 · Ikkinchi buyurtma ID si bilan to‘lov va mijozning jami qarzi",
)


@case
def test_08_targeted_payment(smartup):
    run_targeted_payment(smartup)
