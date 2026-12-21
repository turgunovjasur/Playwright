import pytest

from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)
from tests.regression.test_orders.test_requests.business_cases.partial_request import run_partial_request

GROUP = "partial_request"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    """1. Guruhga alohida tovar yaratish. 2. Saqlangan IDni tekshirish."""
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP)


@price_setup_case
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    """1. Narxni belgilash. 2. Saqlangan 7 000 so‘mni tekshirish."""
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP)


@stock_setup_case
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    """1. Kirim qilish. 2. 10 dona erkin qoldiqni tekshirish."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "Alohida mijoz · Arizadan qisman olish va qoldiqni tiklash", kind="Tayyorlov",
    purpose="Yangi mijozni yaratish va ish zonasiga biriktirish.",
    expected="Mijoz faol va guruhning ish zonasida mavjud.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    """1. Mijozni yaratish. 2. Ish zonasiga bog‘langanini tekshirish."""
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose=GROUP, kind="primary", directory=regression_case_dir,
    )


@order_report_case(
    "Arizadan qisman olish va qoldiqni tiklash", kind="Biznes testi",
    purpose="10 dona arizaga 6 donali yagona buyurtma yaratish va uni bekor qilish.",
    expected="Arizaning erkin miqdori 10 → 4 → 10. Bekor bo‘lgan buyurtma 6 dona, 42 000 so‘m.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_01_partial_request(workflow_order):
    """1. Ariza va qoralama. 2. Qolgan miqdor. 3. Bekor qilish va qoldiq."""
    run_partial_request(workflow_order)
