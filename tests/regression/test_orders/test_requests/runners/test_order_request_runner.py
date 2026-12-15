"""SCN-037 · Savdo arizasidan buyurtma."""
import pytest

from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import run_prepare_catalog, run_prepare_prices, run_prepare_stock
from tests.regression.test_orders.test_requests.business_cases.order_request import request_to_order

pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group("order_request")]


# Tayyorlov
@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    """API orqali guruh mahsulotini kodi bilan topish yoki yaratish va faol holatini tekshirish."""
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, "order_request")


@price_setup_case
@pytest.mark.order_requires('test_000_catalog')
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    """API orqali shu mahsulot narxini 7 000 so‘mga tayyorlash va tekshirish."""
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, "order_request")


@stock_setup_case
@pytest.mark.order_requires('test_001_prices')
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    """2 dona kirimni API orqali tayyorlash va brauzerda ombor qoldig‘ini tekshirish."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, "order_request")


@order_report_case(
    "Ariza uchun mijoz", kind="Tayyorlov",
    purpose="Mijozni ish zonasiga biriktirish.",
    expected="Mijoz faol.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    """Faol mijozni API orqali yaratish va ish zonasiga biriktirish."""
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose="order-request", kind="request", directory=regression_case_dir,
    )


@order_report_case(
    "Arizadan buyurtma yaratish", kind="Biznes testi",
    purpose="Ikki donalik arizani buyurtmaga aylantirish va yakunlash.",
    expected="Yakunlangan ariza va buyurtma IDlari hisobotda bog‘langan. Har ikkisi 2 dona.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_01_request_to_order(workflow_order):
    request_to_order(workflow_order)
