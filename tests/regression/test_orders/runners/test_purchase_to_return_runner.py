"""SCN-029. Bitta mahsulotning xaridi, ombor qabuli, sotuvi, to‘lovi va qaytarilishi."""

import allure
import pytest

from tests.regression.test_orders.business_cases.purchase_to_return import run_purchase_to_return
from tests.regression.test_orders.setup_cases.return_reason import run_prepare_reason
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.groups import GROUP_FEATURES, order_epic
from tests.regression.test_orders.helpers.reporting import order_report_case
from tests.regression.test_orders.setup_cases.catalog_stock import run_prepare_catalog, run_prepare_prices
from tests.regression.test_purchases.setup_cases.supplier import run_prepare_supplier
from tests.regression.test_orders.setup_cases.return_price import run_prepare_return_price

GROUP = "purchase_to_return"
pytestmark = [
    pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP),
    allure.epic(order_epic(GROUP)), allure.feature(GROUP_FEATURES[GROUP]),
]


@order_report_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP)


@order_report_case
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP, initial_price=7000)


@order_report_case
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose="purchase", kind="sale", directory=regression_case_dir,
    )


@order_report_case
@pytest.mark.order_requires("test_000_catalog", "test_00_prepare_client")
def test_01_prepare_supplier(workflow_order):
    run_prepare_supplier(workflow_order)


@order_report_case
@pytest.mark.order_requires()
def test_02_prepare_return_price(business_baseline, workflow_data, regression_case_dir):
    run_prepare_return_price(business_baseline, workflow_data, regression_case_dir)


@order_report_case
@pytest.mark.order_requires("test_00_prepare_client")
def test_03_prepare_reason(workflow_order):
    run_prepare_reason(workflow_order)


@order_report_case
@pytest.mark.order_requires("test_001_prices", "test_01_prepare_supplier", "test_02_prepare_return_price", "test_03_prepare_reason")
def test_04_purchase_to_return(workflow_order):
    run_purchase_to_return(workflow_order)
