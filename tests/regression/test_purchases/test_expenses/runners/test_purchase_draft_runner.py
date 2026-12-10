"""Purchase regression · Xarid qoralamasida xarajatlarni qayta taqsimlash."""
import allure
import pytest

from tests.regression.test_orders.helpers.reporting import order_report_case
from tests.regression.test_orders.setup_cases.catalog_stock import run_prepare_catalog
from tests.regression.test_purchases.test_expenses.business_cases.purchase_draft import check_draft_expense
from tests.regression.test_purchases.groups import FEATURES, purchase_epic
from tests.regression.test_purchases.setup_cases.supplier import run_prepare_supplier

GROUP = "purchase_draft"
pytestmark = [
    pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP),
    allure.epic(purchase_epic(GROUP)), allure.feature(FEATURES[GROUP]),
]


@order_report_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    run_prepare_catalog(business_baseline, catalog_data.setdefault(GROUP, {}), regression_case_dir,
                        GROUP, additional_goods=2)


@order_report_case
@pytest.mark.order_requires("test_000_catalog")
def test_01_prepare_supplier(purchase_case, catalog_data):
    catalog = catalog_data[GROUP]
    with purchase_case(GROUP) as case:
        run_prepare_supplier(case, additional_products=(catalog["goods_2"]["name"], catalog["goods_3"]["name"]))


@order_report_case
@pytest.mark.order_requires("test_01_prepare_supplier")
def test_02_draft_expense(purchase_case, catalog_data):
    catalog = catalog_data[GROUP]
    products = [catalog[key]["name"] for key in ("goods", "goods_2", "goods_3")]
    with purchase_case(GROUP) as case:
        check_draft_expense(case, products)
