"""SCN-043. Bitta Excel faylidan ikki yetkazish sanasiga alohida qoralamalar."""
import pytest

from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)
from tests.regression.test_orders.test_imports.business_cases.order_date_import import run_order_date_import

GROUP = "order_date_import"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "Import mahsulotining narxini 1 500 so‘m qilish", kind="Tayyorlov",
    purpose="Import uchun tayyorlangan mahsulotga narx belgilash.",
    expected="Saqlangan katalog narxi 1 500 so‘m.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP, initial_price=1500)


@stock_setup_case
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP, goods_on_balance="Y")


@order_report_case(
    "Sanalar bo‘yicha import uchun alohida mijoz", kind="Tayyorlov",
    purpose="Mijozni yaratish va ish zonasiga biriktirish.",
    expected="Mijoz IDsi va ish zonasiga a’zoligi tasdiqlangan.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose="order-date-import", kind="dates", directory=regression_case_dir,
    )


@order_report_case(
    "C01 · Ikki yetkazish sanali Excel faylini import qilish", kind="Biznes testi",
    purpose="Ro‘yxatdan bitta faylda buyurtma sanasi bir xil, yetkazish kunlari farqli ikki qatorni saqlash.",
    expected="Shu mijozga ikki ID yaratilgan. Kartalarda tegishli sana, 1 va 3 dona, jami 1 500 va 4 500 so‘m.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_01_import_two_dates(workflow_order, catalog_data, regression_case_dir):
    run_order_date_import(workflow_order, catalog_data, regression_case_dir)
