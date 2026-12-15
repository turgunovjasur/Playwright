"""Purchase regression · Qo‘shimcha xarajatni partiyaga taqsimlash."""
import pytest

from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import run_prepare_catalog
from tests.regression.test_purchases.test_expenses.business_cases.landed_cost import landed_cost
from tests.regression.test_purchases.flows.expenses import post_expense
from tests.regression.test_purchases.setup_cases.supplier import run_prepare_supplier

GROUP = "landed_cost"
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


@order_report_case(
    "Qo‘shimcha xarajatni partiyaga taqsimlash", kind="Biznes testi",
    purpose="Qo‘shimcha xarajatni partiyaga taqsimlash.",
    expected="6 dona uchun tannarx 30 000 + 3 000 = 33 000 so‘m.",
)
@pytest.mark.order_requires("test_01_prepare_supplier")
def test_02_landed_cost(purchase_case):
    with purchase_case(GROUP) as case:
        landed_cost(case)


@order_report_case(
    "Ixtiyoriy analitikasiz xarajatni o‘tkazish", kind="Biznes testi",
    purpose="«Статья расходов»ni to‘ldirib, «Расход» analitikasini bo‘sh qoldirish.",
    expected="3 000 so‘mlik hujjat o‘z IDsi bo‘yicha ro‘yxatda «Проведено = Да» holatida.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_03_post_without_expense_dimension(purchase_case):
    with purchase_case(GROUP) as case:
        post_expense(case, "Сумма", fill_dimension=False)
