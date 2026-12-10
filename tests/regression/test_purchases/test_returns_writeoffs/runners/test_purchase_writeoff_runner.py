"""Purchase regression · Bojxonadagi xarid bo‘yicha hisobdan chiqarish."""
import allure
import pytest

from tests.regression.test_orders.helpers.reporting import order_report_case
from tests.regression.test_orders.setup_cases.catalog_stock import run_prepare_catalog
from tests.regression.test_purchases.test_returns_writeoffs.business_cases.mobile_writeoff import mobile_writeoff
from tests.regression.test_purchases.test_returns_writeoffs.business_cases.purchase_writeoff import purchase_writeoff
from tests.regression.test_purchases.groups import FEATURES, purchase_epic
from tests.regression.test_purchases.setup_cases.supplier import run_prepare_supplier

GROUP = "purchase_writeoff"
pytestmark = [
    pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP),
    allure.epic(purchase_epic(GROUP)), allure.feature(FEATURES[GROUP]),
]


@order_report_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    run_prepare_catalog(business_baseline, catalog_data.setdefault(GROUP, {}), regression_case_dir, GROUP)


@order_report_case
@pytest.mark.order_requires("test_000_catalog")
def test_01_prepare_supplier(purchase_case):
    with purchase_case(GROUP) as case:
        run_prepare_supplier(case)


@order_report_case
@pytest.mark.order_requires("test_01_prepare_supplier")
def test_02_purchase_writeoff(purchase_case):
    with purchase_case(GROUP) as case:
        purchase_writeoff(case)


@order_report_case
@pytest.mark.order_requires("test_02_purchase_writeoff")
def test_03_mobile_writeoff(purchase_case):
    with purchase_case(GROUP) as case:
        mobile_writeoff(case)
