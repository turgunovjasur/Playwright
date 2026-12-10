"""SCN-030 · Xarid bilan birga va qisman ombor kirimi."""
import pytest

from tests.regression.test_orders.helpers.reporting import order_report_case
from tests.regression.test_orders.setup_cases.catalog_stock import run_prepare_catalog
from tests.regression.test_purchases.test_receipts.business_cases.receipts import automatic_receipt, partial_receipts
from tests.regression.test_purchases.groups import GROUP
from tests.regression.test_purchases.setup_cases.supplier import run_prepare_supplier

FLOWS = ("automatic_receipt", "partial_receipts")
pytestmark = [
    pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP),
]


@order_report_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    for flow in FLOWS:
        run_prepare_catalog(business_baseline, catalog_data.setdefault(flow, {}), regression_case_dir, flow)


@order_report_case
@pytest.mark.order_requires("test_000_catalog")
def test_01_prepare_suppliers(purchase_case):
    for flow in FLOWS:
        with purchase_case(flow) as case:
            run_prepare_supplier(case)


@order_report_case
@pytest.mark.order_requires("test_01_prepare_suppliers")
def test_02_automatic_receipt(purchase_case):
    with purchase_case("automatic_receipt") as case:
        automatic_receipt(case)


@order_report_case
@pytest.mark.order_requires("test_01_prepare_suppliers")
def test_03_partial_receipts(purchase_case):
    with purchase_case("partial_receipts") as case:
        partial_receipts(case)
