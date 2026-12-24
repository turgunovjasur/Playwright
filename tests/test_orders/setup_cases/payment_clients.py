"""Payment testlari uchun runnerda ko'rinadigan ikkita mustaqil tayyorlov."""

import allure
import pytest

from tests.test_orders.helpers.preparations.payment_clients import prepare_payment_client

pytestmark = [pytest.mark.orders, pytest.mark.order_positive,
              allure.epic("Orders"), allure.feature("Order"),
              allure.story("Payment klientlarini API orqali tayyorlash")]


def run_ordinary_payment_client(business_baseline, payment_clients, module_case_dir):
    """1. Oddiy payment case uchun unique klient yaratish.
    2. Model va setup xona membershipini tekshirish.
    3. Faqat tekshirilgan klientni ordinary consumerga uzatish.
    """
    payment_clients["ordinary"] = {"status": "process"}
    try:
        payment_clients["ordinary"] = prepare_payment_client(
            business_baseline, kind="ordinary", directory=module_case_dir)
    except Exception:
        payment_clients["ordinary"]["status"] = "failed"
        raise


def run_promoted_payment_client(business_baseline, payment_clients, module_case_dir):
    """1. Aksiya payment case uchun boshqa unique klient yaratish.
    2. Model va setup xona membershipini tekshirish.
    3. Faqat tekshirilgan klientni promoted consumerga uzatish.
    """
    payment_clients["promoted"] = {"status": "process"}
    try:
        payment_clients["promoted"] = prepare_payment_client(
            business_baseline, kind="promoted", directory=module_case_dir)
    except Exception:
        payment_clients["promoted"]["status"] = "failed"
        raise
