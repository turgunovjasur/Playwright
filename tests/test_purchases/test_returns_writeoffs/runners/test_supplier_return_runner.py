"""Purchase · Ikki donani original partiyadan qaytarish."""
import pytest

from tests.test_purchases.setup_cases.supplier import prepare_group_supplier
from tests.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case,
)
from tests.test_orders.setup_cases.catalog_stock import run_prepare_catalog
from tests.test_purchases.test_returns_writeoffs.business_cases.supplier_return import supplier_return

GROUP = "supplier_return"
pytestmark = [pytest.mark.purchases, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, module_case_dir):
    run_prepare_catalog(business_baseline, catalog_data.setdefault(GROUP, {}), module_case_dir, GROUP)


@order_report_case(
    "Yetkazib beruvchini tayyorlash", kind="Tayyorlov",
    purpose="Guruh mahsulotini yetkazib beruvchiga biriktirish.",
    expected="Mahsulot biriktirilgan.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_01_prepare_supplier(purchase_case):
    prepare_group_supplier(purchase_case, GROUP, attach_room=True)


@order_report_case(
    "Ikki donani original partiyadan qaytarish", kind="Biznes testi",
    purpose="Ikki donani original partiyadan qaytarish.",
    expected="10 donadan 8 dona qoladi, avans 10 000 so‘m.",
)
@pytest.mark.order_requires("test_01_prepare_supplier")
def test_02_supplier_return(purchase_case):
    with purchase_case(GROUP) as case:
        supplier_return(case)
