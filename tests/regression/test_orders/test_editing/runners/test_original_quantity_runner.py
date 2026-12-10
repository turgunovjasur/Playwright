"""SCN-042. Eski Заказы’da miqdorni tahrirlash va saqlangan summalarni tekshirish."""
import allure
import pytest

from tests.regression.test_orders.groups import GROUP_FEATURES, order_epic
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import order_report_case
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)
from tests.regression.test_orders.test_editing.business_cases.original_quantity import run_original_quantity
from tests.regression.test_orders.test_editing.business_cases.ordinary_goods_vat import run_ordinary_goods_vat
from tests.regression.helpers.runtime import order_page_context

GROUP = "original_quantity"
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
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP, initial_price=1500)


@order_report_case
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP, goods_on_balance="N")


@order_report_case
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose="original-quantity", kind="edit", directory=regression_case_dir,
    )


@order_report_case
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_01_original_quantity(workflow_order):
    run_original_quantity(workflow_order)


@order_report_case
@pytest.mark.order_requires()
def test_02_ordinary_goods_vat(session_browser, api_business_baseline, regression_case_dir, request):
    with order_page_context(session_browser, request.node) as admin_page:
        run_ordinary_goods_vat(admin_page, api_business_baseline, regression_case_dir)
