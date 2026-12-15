"""Bitta klientning ikki orderini bitta kirimdan ketma-ket yopish."""
import pytest

from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.workflows import run_multi_payment_client
from tests.regression.test_orders.test_payments.business_cases.multiple_orders import run_first_order, run_second_order, run_shared_cashin, run_partial_first, run_finish_first, run_finish_second
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group("multi_payments")]

from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)

@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    """Exact lookup → missing catalog create → saved ID/name verification."""
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, "multi_payments")

@price_setup_case
@pytest.mark.order_requires('test_000_catalog')
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    """Read saved prices → set missing own price → verify 7000."""
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, "multi_payments")

@stock_setup_case
@pytest.mark.order_requires('test_001_prices')
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    """Own posted documents → live UI physical/reserved/free stock."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, "multi_payments")

@order_report_case(
    "Ikki order uchun bitta alohida klient", kind="Tayyorlov",
    purpose="Ikkala order va umumiy to‘lov uchun boshqa testlardan ajratilgan klient yaratish.",
    expected="Yangi klient faol va kerakli ish zonasiga biriktirilgan.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline,workflow_data,regression_case_dir):
    run_multi_payment_client(business_baseline,workflow_data,regression_case_dir)

@order_report_case(
    "Birinchi orderning qarzi: 14 000 so‘m", kind="Biznes testi",
    purpose="Balansi 0 bo‘lgan klientga 2 dona mahsulotdan order yaratish, jo‘natish va arxivlash.",
    expected="Aynan birinchi orderning qarzi 14 000 so‘m. Klient avansi 0.",
)
@pytest.mark.order_requires('test_002_stock', 'test_00_prepare_client')
def test_01_first_order(workflow_order):
    run_first_order(workflow_order)

@order_report_case(
    "Ikkinchi order: 21 000 so‘m; jami qarz 35 000", kind="Biznes testi",
    purpose="Shu klientga yana 3 dona mahsulotdan alohida order yaratish, jo‘natish va arxivlash.",
    expected="Orderlarning IDlari turlicha. Birinchi order qarzi 14 000, ikkinchisi 21 000 so‘m. Umumiy qarz 35 000, avans 0.",
)
@pytest.mark.order_requires('test_002_stock', 'test_01_first_order')
def test_02_second_order(workflow_order):
    run_second_order(workflow_order)

@order_report_case(
    "Ikkala order uchun bitta 40 000 so‘mlik kirim", kind="Biznes testi",
    purpose="Avtomatik qarz yopishni o‘chirib, klientdan 40 000 so‘m qabul qilish.",
    expected="Ikkala order qarzi o‘zgarmaydi: 14 000 va 21 000 so‘m. Umumiy qarz 35 000, avans 40 000, balans 5 000 so‘m.",
)
@pytest.mark.order_requires('test_002_stock', 'test_02_second_order')
def test_03_shared_cashin(workflow_order):
    run_shared_cashin(workflow_order)

@order_report_case(
    "Birinchi orderga 6 000 so‘m qisman to‘lov", kind="Biznes testi",
    purpose="Umumiy avansdan faqat birinchi orderga 6 000 so‘m ajratish.",
    expected="Birinchi orderning qolgan qarzi 8 000 so‘m bo‘ladi. Ikkinchi order qarzi 21 000 so‘mligicha qoladi. Avans 34 000 so‘m.",
)
@pytest.mark.order_requires('test_002_stock', 'test_03_shared_cashin')
def test_04_partial_first(workflow_order):
    run_partial_first(workflow_order)

@order_report_case(
    "Birinchi orderning qolgan 8 000 so‘mini yopish", kind="Biznes testi",
    purpose="Avansdan birinchi orderning qolgan 8 000 so‘m qarzini to‘lash.",
    expected="Birinchi order qarzi to‘liq yopiladi. Faqat ikkinchi orderning 21 000 so‘m qarzi qoladi. Avans 26 000 so‘m.",
)
@pytest.mark.order_requires('test_002_stock', 'test_04_partial_first')
def test_05_finish_first(workflow_order):
    run_finish_first(workflow_order)

@order_report_case(
    "Ikkinchi order yopiladi; avansda 5 000 so‘m qoladi", kind="Biznes testi",
    purpose="Avansdan ikkinchi orderning 21 000 so‘m qarzini to‘liq to‘lash.",
    expected="Ikkala order qarzi 0. Ortiqcha 5 000 so‘m klient avansi va balansida saqlanadi.",
)
@pytest.mark.order_requires('test_002_stock', 'test_05_finish_first')
def test_06_finish_second(workflow_order):
    run_finish_second(workflow_order)
