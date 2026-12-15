"""Katalog narxi o‘zgarganda eski va yangi orderning narxini solishtirish."""
import pytest

from tests.regression.test_orders.helpers.flows.price_draft import create_price_draft

from tests.regression.test_orders.helpers.preparations.change_catalog_price import run_change_catalog_price
from tests.regression.test_orders.test_prices.business_cases.catalog_price_history import run_original_and_picker
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)

GROUP = "catalog_price_history"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "Boshlang‘ich katalog narxini belgilash", kind="Tayyorlov",
    purpose="Guruh mahsulotiga 1 000 so‘mlik narx belgilash.",
    expected="Katalogdan qayta o‘qilgan narx 1 000 so‘m.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP, initial_price=1000)


@stock_setup_case
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "Qoralamalar uchun alohida klient", kind="Tayyorlov",
    purpose="Guruh klientini yaratish va ish zonasiga biriktirish.",
    expected="Ikkala order bir klientga tegishli.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose="catalog-price", kind="history", directory=regression_case_dir,
    )


@order_report_case(
    "Eski narxda qoralama saqlash", kind="Biznes testi",
    purpose="Ikki dona mahsulotni 1 000 so‘mdan saqlab, orderni qayta ochish.",
    expected="Saqlangan qator va order jami 2 000 so‘m.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_01_original_draft(workflow_order):
    create_price_draft(workflow_order, key="original_draft", price=1000)


@order_report_case(
    "Katalog narxini 1 500 so‘mga o‘zgartirish", kind="Biznes testi",
    purpose="Birinchi order saqlanganidan keyin guruh mahsuloti narxini yangilash.",
    expected="Aynan shu mahsulot va narx turida katalog narxi 1 500 so‘m.",
)
@pytest.mark.order_requires("test_01_original_draft")
def test_02_change_catalog_price(business_baseline, catalog_data, workflow_data, regression_case_dir):
    run_change_catalog_price(business_baseline, catalog_data, workflow_data, regression_case_dir)


@order_report_case(
    "Yangi orderdagi narxni tekshirish", kind="Biznes testi",
    purpose="Shu klient va mahsulot bilan ikkinchi qoralamani saqlab, ko‘rish va tahrirlashga qayta ochish.",
    expected="Order IDsi yangi, qator 2 × 1 500, jami 3 000 so‘m.",
)
@pytest.mark.order_requires("test_02_change_catalog_price")
def test_03_new_draft(workflow_order):
    create_price_draft(workflow_order, key="new_draft", price=1500)


@order_report_case(
    "Eski order va bo‘sh Подбор", kind="Biznes testi",
    purpose="Birinchi orderni ko‘rish va tahrirlashga ochib, Подбор oynasini tanlovsiz yopish.",
    expected="Eski qator 2 × 1 000 va yakuniy summa 2 000 so‘m saqlanadi.",
)
@pytest.mark.order_requires("test_02_change_catalog_price")
def test_04_original_and_picker(workflow_order):
    run_original_and_picker(workflow_order)
