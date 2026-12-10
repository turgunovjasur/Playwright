"""Yetkazilgan buyurtmaning bir qismi rad etilganda sotuv summasi va hisobi."""
import allure
import pytest

from tests.regression.test_orders.groups import GROUP_FEATURES, order_epic
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import order_report_case
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)
from tests.regression.test_orders.setup_cases.quantity_discount import run_prepare_quantity_discount
from tests.regression.test_orders.test_returns.business_cases.partial_refusal import run_partial_refusal

GROUP = "partial_refusal"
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
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP)


@order_report_case
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP)


@order_report_case
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose="partial-refusal", kind="delivery", directory=regression_case_dir,
    )


@order_report_case
@pytest.mark.order_requires("test_001_prices")
def test_01_prepare_discount(business_baseline, workflow_data, regression_case_dir):
    run_prepare_quantity_discount(
        business_baseline, workflow_data.setdefault("promotions", {}), regression_case_dir,
    )


@order_report_case
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client", "test_01_prepare_discount")
def test_02_partial_refusal(workflow_order):
    run_partial_refusal(workflow_order)
