"""SCN-033 · Xarid so‘rovidan shu partiya sotuvi va mijoz qarzigacha."""
import pytest

from tests.regression.test_orders.helpers.reporting import order_report_case
from tests.regression.test_orders.setup_cases.catalog_stock import run_prepare_catalog, run_prepare_prices
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_purchases.test_receipts.business_cases.purchase_request import purchase_request, sell_received_lot
from tests.regression.test_purchases.setup_cases.supplier import run_prepare_supplier

GROUP = "purchase_request"
pytestmark = [
    pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP),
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
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    run_prepare_prices(business_baseline, catalog_data[GROUP], regression_case_dir, GROUP)


@order_report_case
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data.setdefault(GROUP, {})["client"] = prepare_order_client(
        business_baseline, purpose="purchase", kind="sale", directory=regression_case_dir)


@order_report_case
@pytest.mark.order_requires("test_01_prepare_supplier")
def test_02_purchase_request(purchase_case):
    with purchase_case(GROUP) as case:
        purchase_request(case)


@order_report_case
@pytest.mark.order_requires("test_02_purchase_request", "test_001_prices", "test_00_prepare_client")
def test_03_sell_received_lot(purchase_case):
    with purchase_case(GROUP) as case:
        sell_received_lot(case)
