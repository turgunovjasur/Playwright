"""Purchase regression · Ikki to‘lovni xarid qarziga yopish."""
from decimal import Decimal

import pytest

from tests.regression.test_orders.helpers.flows.settlement import post_cashin
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import run_prepare_catalog
from tests.regression.test_purchases.test_payments.business_cases.supplier_payment import supplier_payment
from tests.regression.test_purchases.setup_cases.supplier import run_prepare_supplier, attach_supplier_to_room

GROUP = "supplier_payment"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    run_prepare_catalog(business_baseline, catalog_data.setdefault(GROUP, {}), regression_case_dir, GROUP)


@order_report_case(
    "Yetkazib beruvchini tayyorlash", kind="Tayyorlov",
    purpose="Guruh mahsulotini yetkazib beruvchiga biriktirish.",
    expected="Mahsulot biriktirilgan.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_01_prepare_supplier(purchase_case):
    with purchase_case(GROUP) as case:
        run_prepare_supplier(case)
        attach_supplier_to_room(case)


@order_report_case(
    "Kassani tayyorlash", kind="Tayyorlov",
    purpose="Alohida test klientidan kassaga kirim.",
    expected="50 000 so‘m sinov to‘lovlari uchun tayyor.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_01_fund_cashbox(purchase_case, business_baseline, regression_case_dir):
    client = prepare_order_client(business_baseline, purpose="purchase", kind="cashbox", directory=regression_case_dir)
    with purchase_case(GROUP) as case:
        post_cashin(case.page, client=client["name"], number="F" + case.reference, amount=Decimal(50000))


@order_report_case(
    "Ikki to‘lovni xarid qarziga yopish", kind="Biznes testi",
    purpose="Ikki to‘lovni xarid qarziga yopish.",
    expected="50 000 so‘m qarz avval 30 000, keyin 0 bo‘ladi.",
)
@pytest.mark.order_requires("test_01_prepare_supplier", "test_01_fund_cashbox")
def test_02_supplier_payment(purchase_case):
    with purchase_case(GROUP) as case:
        supplier_payment(case)
