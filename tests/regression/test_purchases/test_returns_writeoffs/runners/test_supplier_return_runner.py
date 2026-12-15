"""Purchase regression · Ikki donani original partiyadan qaytarish."""
import pytest

from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import run_prepare_catalog
from tests.regression.test_purchases.test_returns_writeoffs.business_cases.supplier_return import supplier_return
from tests.regression.test_purchases.setup_cases.supplier import attach_supplier_to_room, run_prepare_supplier

GROUP = "supplier_return"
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
    "Ikki donani original partiyadan qaytarish", kind="Biznes testi",
    purpose="Ikki donani original partiyadan qaytarish.",
    expected="10 donadan 8 dona qoladi, avans 10 000 so‘m.",
)
@pytest.mark.order_requires("test_01_prepare_supplier")
def test_02_supplier_return(purchase_case):
    with purchase_case(GROUP) as case:
        supplier_return(case)
