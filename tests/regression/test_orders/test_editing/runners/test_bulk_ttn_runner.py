import pytest

from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)
from tests.regression.test_orders.test_editing.business_cases.bulk_ttn import run_bulk_ttn

GROUP = "bulk_ttn"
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
    """1. Kirim qilish. 2. 6 dona erkin qoldiqni tekshirish."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "Alohida mijoz · Uchta qoralamadan faqat ikkitasiga TTN berish", kind="Tayyorlov",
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
    "Uchta qoralamadan faqat ikkitasiga TTN berish", kind="Biznes testi",
    purpose="Bir mijozga tegishli uchta yangi buyurtmaning ikkitasiga ro‘yxatdan bir xil TTN biriktirish.",
    expected="Tanlangan ikki kartada yangi raqam, uchinchi kartada asl TTN. Uchalasida miqdor o‘zgarishsiz.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_01_bulk_ttn(workflow_order):
    """1. Uchta qoralama. 2. Ikkitasini tanlash. 3. Uchta kartani qayta tekshirish."""
    run_bulk_ttn(workflow_order)
