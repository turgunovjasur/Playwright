"""SCN-027. Ikki qoralamani XMLga eksport qilish."""
import pytest

from tests.regression.test_orders.helpers.preparations.change_catalog_price import run_change_catalog_price
from tests.regression.test_orders.test_export.business_cases.order_xml import run_xml_draft, run_export
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)

GROUP = "order_xml"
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
    "Eksport uchun alohida klient", kind="Tayyorlov",
    purpose="Guruh klientini ish zonasiga biriktirish.",
    expected="Klient ID va nomi tasdiqlangan.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose="xml-export", kind="orders", directory=regression_case_dir,
    )


@order_report_case(
    "Eski narxda qoralama saqlash", kind="Biznes testi",
    purpose="Ikki dona mahsulotni 1 000 so‘mdan saqlab, orderni qayta ochish.",
    expected="Saqlangan qator va order jami 2 000 so‘m.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_01_original_draft(workflow_order, catalog_data):
    run_xml_draft(workflow_order, catalog_data, key="original_draft", price=1000)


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
def test_03_new_draft(workflow_order, catalog_data):
    run_xml_draft(workflow_order, catalog_data, key="new_draft", price=1500)


@order_report_case(
    "Ikkala buyurtmani XML faylida tekshirish", kind="Biznes testi",
    purpose="Tanlangan qoralamalarni eksport qilish.",
    expected="Faqat ikki ID, aynan shu klient va mahsulot, 2 dona, narxlar 1 000 va 1 500, summalar 2 000 va 3 000.",
)
@pytest.mark.order_requires("test_01_original_draft", "test_03_new_draft")
def test_04_export(workflow_order, regression_case_dir):
    run_export(workflow_order, regression_case_dir)
