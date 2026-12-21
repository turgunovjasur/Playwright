"""API-02 · Bitta xaridga 6 va 4 donalik kirim"""
import allure
import pytest

from tests.api.core.public_client import check
from tests.api.core.reporting import business_case
from tests.api.helpers.receipts import prepare, receive_purchase


pytestmark = pytest.mark.api_external


def run_receipts(smartup):
    """1. QA tovari. 2. Xarid. 3. Ikki kirim. 4. Jami qoldiq."""
    with allure.step("1 · Alohida tovar va yetkazib beruvchini tayyorlash"):
        prepared = prepare(smartup)
    ending_stock = receive_purchase(smartup, prepared, (6, 4), verify_purchase_stock=True)
    with allure.step("4 · Ikki kirimning yakuniy qoldig‘i"):
        check("Ombor", ending_stock, (10, 10))


case = business_case(
    run_receipts, "API-02 · Bitta xaridga 6 va 4 donalik kirim",
)


@case
def test_02_split_purchase_receipts(smartup):
    run_receipts(smartup)
