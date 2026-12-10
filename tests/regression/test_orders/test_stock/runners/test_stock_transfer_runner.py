"""SCN-039. Sotuv omborini to‘ldirish va 5 donani shu ombordan sotish."""
import allure
import pytest

from tests.regression.test_orders.groups import GROUP_FEATURES, order_epic
from tests.regression.test_orders.helpers.reporting import order_report_case

from tests.regression.test_orders.test_stock.setup_cases.two_warehouses import (
    run_prepare_two_warehouse_client, run_prepare_two_warehouses,
    run_prepare_two_warehouse_stock,
)
from tests.regression.test_orders.test_stock.business_cases.transfer_sale import transfer_three, sell_from_destination

from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)

pytestmark = [
    pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group("stock_transfer"),
    allure.epic(order_epic("stock_transfer")), allure.feature(GROUP_FEATURES["stock_transfer"]),
]


@order_report_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    """Exact lookup → missing catalog create → saved ID/name verification."""
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, "stock_transfer")


@order_report_case
@pytest.mark.order_requires('test_000_catalog')
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    """Read saved prices → set missing own price → verify 7000."""
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, "stock_transfer")


@order_report_case
@pytest.mark.order_requires('test_001_prices')
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    """Own posted documents → live UI physical/reserved/free stock."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, "stock_transfer")


@order_report_case
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    run_prepare_two_warehouse_client(business_baseline, workflow_data, regression_case_dir)


@order_report_case
@pytest.mark.order_requires('test_00_prepare_client')
def test_01_prepare_warehouses(workflow_order, regression_case_dir):
    run_prepare_two_warehouses(workflow_order, regression_case_dir)


@order_report_case
@pytest.mark.order_requires('test_002_stock', 'test_01_prepare_warehouses')
def test_02_prepare_stock(workflow_order, regression_case_dir):
    run_prepare_two_warehouse_stock(workflow_order, regression_case_dir, minimums=(10, 2))


@order_report_case
@pytest.mark.order_requires("test_02_prepare_stock")
def test_03_transfer(workflow_order):
    transfer_three(workflow_order)


@order_report_case
@pytest.mark.order_requires("test_03_transfer")
def test_04_sell(workflow_order):
    sell_from_destination(workflow_order)
