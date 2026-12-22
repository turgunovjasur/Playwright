"""SCN-059. Yangi buyurtmadan mijozning umumiy hisob-kitobigacha."""
import pytest

from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)
from tests.regression.test_orders.test_payments.business_cases.client_offset import (
    run_archive_order, run_client_offset, run_create_order, run_post_payment,
)
from tests.regression.test_orders.test_payments.setup_cases.offset_client import prepare_offset_client

GROUP = "client_offset"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP)


@price_setup_case
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP)


@stock_setup_case
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "Hisob-kitob uchun mijozni tayyorlash", kind="Tayyorlov",
    purpose="Ish zonasidagi mijozlarni tekshirib, hisob-kitob uchun mijozni belgilash.",
    expected="Yagona setup mijozi tasdiqlanadi yoki bir nechta mijoz bo‘lsa alohida mijoz yaratiladi.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data["client"] = prepare_offset_client(business_baseline, regression_case_dir)


@order_report_case(
    "7 000 so‘mlik yangi buyurtma", kind="Biznes testi",
    purpose="Avtomatik to‘lgan maydonlarni tekshirish, bitta mahsulotni saqlash va kartani qayta ochish.",
    expected="Buyurtma IDsi, sanalar, mijoz, mahsulot va 7 000 so‘m saqlangan. Status Новый.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_01_create_order(workflow_order):
    run_create_order(workflow_order)


@order_report_case(
    "Новый → Архив va qarz tafsilotlari", kind="Biznes testi",
    purpose="Yaratilgan buyurtmani bevosita arxivga o‘tkazish.",
    expected="Buyurtma faol ro‘yxatdan chiqadi. Shu ID bo‘yicha qarz 7 000, balans −7 000 so‘m.",
)
@pytest.mark.order_requires("test_01_create_order")
def test_02_archive_order(workflow_order):
    run_archive_order(workflow_order)


@order_report_case(
    "Mijozdan naqd to‘lovni o‘tkazish", kind="Biznes testi",
    purpose="Kirim formasidagi balans va avtomatik hisob-kitobning boshlang‘ich holatini tekshirish.",
    expected="7 000 so‘m kirim o‘tkaziladi. Qarz va avans 7 000 so‘mdan, balans nol.",
)
@pytest.mark.order_requires("test_02_archive_order")
def test_03_post_payment(workflow_order):
    run_post_payment(workflow_order)


@order_report_case(
    "Mijoz qarzini avans bilan yopish", kind="Biznes testi",
    purpose="Взаиморасчет oynasida sana va to‘rtta belgilangan parametrni tekshirib, hisob-kitobni tasdiqlash.",
    expected="Qarz, avans va balans nol. Tarixda shu buyurtma uchun bitta 7 000 so‘mlik hisob-kitob bor.",
)
@pytest.mark.order_requires("test_03_post_payment")
def test_04_client_offset(workflow_order):
    run_client_offset(workflow_order)
