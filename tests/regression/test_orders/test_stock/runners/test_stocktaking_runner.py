"""SCN-040 · Inventarizatsiya."""
import pytest

from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import run_prepare_catalog, run_prepare_prices, run_prepare_stock
from tests.regression.test_orders.test_stock.business_cases.stocktaking import count_stock

pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group("stocktaking")]


# Tayyorlov
@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    """API orqali guruh mahsulotini kodi bilan topish yoki yaratish va faol holatini tekshirish."""
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, "stocktaking", additional_goods=2)


@price_setup_case
@pytest.mark.order_requires('test_000_catalog')
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    """API orqali shu mahsulot narxini 7 000 so‘mga tayyorlash va tekshirish."""
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, "stocktaking")


@stock_setup_case
@pytest.mark.order_requires('test_001_prices')
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    """Uch mahsulotga 10 donadan kirimni API orqali tayyorlash va brauzerda ombor qoldig‘ini tekshirish."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, "stocktaking")


@order_report_case(
    "10 donalik qoldiqda 10 dona sanaldi", kind="Biznes testi",
    purpose="Sanoq hujjatini o‘tkazish.",
    expected="Inventarizatsiya farqi 0, qoldiq 10 dona.",
)
@pytest.mark.order_requires("test_002_stock")
def test_count_equal(catalog_order, catalog_data):
    count_stock(catalog_order, catalog_data["goods"], 10)


@order_report_case(
    "10 donalik qoldiqda 11 dona sanaldi", kind="Biznes testi",
    purpose="Sanoq hujjatini o‘tkazish.",
    expected="Inventarizatsiya farqi 1, qoldiq 11 dona.",
)
@pytest.mark.order_requires("test_002_stock")
def test_count_surplus(catalog_order, catalog_data):
    count_stock(catalog_order, catalog_data["goods_2"], 11)


@order_report_case(
    "10 donalik qoldiqda 9 dona sanaldi", kind="Biznes testi",
    purpose="Sanoq hujjatini o‘tkazish.",
    expected="Inventarizatsiya farqi -1, qoldiq 9 dona.",
)
@pytest.mark.order_requires("test_002_stock")
def test_count_shortage(catalog_order, catalog_data):
    count_stock(catalog_order, catalog_data["goods_3"], 9)
