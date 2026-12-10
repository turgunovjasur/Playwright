"""Katalog narxi o‘zgarganda eski va yangi orderning narxini solishtirish."""
import allure
import pytest

from tests.regression.test_orders.helpers.flows.price_draft import create_price_draft

from tests.regression.test_orders.helpers.preparations.change_catalog_price import run_change_catalog_price
from tests.regression.test_orders.test_prices.business_cases.catalog_price_history import run_original_and_picker
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.groups import GROUP_FEATURES, order_epic
from tests.regression.test_orders.helpers.reporting import order_report_case
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)

GROUP = "catalog_price_history"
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
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP, initial_price=1000)


@order_report_case
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP)


@order_report_case
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose="catalog-price", kind="history", directory=regression_case_dir,
    )


@order_report_case
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_01_original_draft(workflow_order):
    create_price_draft(workflow_order, key="original_draft", price=1000)


@order_report_case
@pytest.mark.order_requires("test_01_original_draft")
def test_02_change_catalog_price(business_baseline, catalog_data, workflow_data, regression_case_dir):
    run_change_catalog_price(business_baseline, catalog_data, workflow_data, regression_case_dir)


@order_report_case
@pytest.mark.order_requires("test_02_change_catalog_price")
def test_03_new_draft(workflow_order):
    create_price_draft(workflow_order, key="new_draft", price=1500)


@order_report_case
@pytest.mark.order_requires("test_02_change_catalog_price")
def test_04_original_and_picker(workflow_order):
    run_original_and_picker(workflow_order)
