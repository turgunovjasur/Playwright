"""Tayyor foiz, summali chegirmalar va bonus bilan ishlash."""
import pytest

from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.workflows import run_discount_client,run_workflow_promotions
from tests.regression.test_orders.setup_cases.margin import run_prepare_margin
from tests.regression.test_orders.test_discounts.business_cases.preset_discount import (
    run_order_discount_mode_roundtrip, run_preset_discount,
)
from tests.regression.test_orders.test_discounts.business_cases.manual_discount import run_line_amount,run_order_amount,run_amounts_with_bonus
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group("manual_discounts")]

from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)

@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    """Exact lookup → missing catalog create → saved ID/name verification."""
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, "manual_discounts")

@price_setup_case
@pytest.mark.order_requires('test_000_catalog')
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    """Read saved prices → set missing own price → verify 7000."""
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, "manual_discounts")

@stock_setup_case
@pytest.mark.order_requires('test_001_prices')
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    """Own posted documents → live UI physical/reserved/free stock."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, "manual_discounts")

@order_report_case(
    "Chegirma testlari uchun alohida klient", kind="Tayyorlov",
    purpose="Chegirmali orderlar uchun yangi klient yaratish va ish zonasiga biriktirish.",
    expected="Klient saqlangan va kerakli ish zonasiga biriktirilgan.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline,workflow_data,regression_case_dir):
    run_discount_client(business_baseline,workflow_data,regression_case_dir)

@order_report_case(
    "Qo‘lda chegirma bilan ishlatiladigan bonus", kind="Tayyorlov",
    purpose="10 dona mahsulot xaridiga boshqa mahsulotdan 1 dona bepul bonus beradigan ixtiyoriy aksiyani tayyorlash.",
    expected="Test uchun alohida bonus aksiyasi saqlangan va orderda tanlashga tayyor.",
)
@pytest.mark.order_requires('test_001_prices')
def test_01_prepare_promotions(business_baseline,workflow_data):
    run_workflow_promotions(business_baseline,workflow_data)

@order_report_case(
    "Tayyor 10% chegirmani tayyorlash va biriktirish", kind="Tayyorlov",
    purpose="Katalogdagi faol 10% chegirmani ishlatish; mavjud bo‘lmasa yaratish. Uni test filiali hamda ish zonasiga biriktirish.",
    expected="Chegirma 10% qiymat bilan saqlangan va ikkala joyga biriktirilgan. Avvalgi chegirma bog‘lanishlari saqlangan.",
)
@pytest.mark.order_requires()
def test_02_prepare_margin(order_page,business_baseline,workflow_data,regression_case_dir):
    run_prepare_margin(order_page,business_baseline,workflow_data,regression_case_dir)

@order_report_case(
    "Tayyor −10% chegirma: jami 12 600 so‘m", kind="Biznes testi",
    purpose="Har biri 7 000 so‘mdan 2 dona mahsulot uchun katalogdagi tayyor −10% chegirmani tanlash.",
    expected="Mahsulot chegirmasi 1 400, jami 12 600 so‘m. Orderga qo‘shimcha umumiy chegirma va bonus yo‘q. Saqlash va tahrirga qayta ochishda qiymatlar mos.",
)
@pytest.mark.order_requires('test_002_stock', 'test_00_prepare_client', 'test_02_prepare_margin')
def test_03_preset_discount(workflow_order):
    run_preset_discount(workflow_order)

@order_report_case(
    "Har donaga 100 so‘m chegirma: jami 13 800", kind="Biznes testi",
    purpose="Har biri 7 000 so‘mdan 2 dona mahsulotning har biriga qo‘lda 100 so‘m chegirma berish.",
    expected="Qator chegirmasi 2 × 100 = 200 so‘m, jami 13 800 so‘m. Orderga umumiy chegirma yo‘q. Saqlangach va qayta ochilganda har dona uchun −100 qiymati saqlangan.",
)
@pytest.mark.order_requires('test_002_stock', 'test_00_prepare_client')
def test_04_line_amount(workflow_order):
    run_line_amount(workflow_order)

@order_report_case(
    "Butun orderga 200 so‘m chegirma: jami 13 800", kind="Biznes testi",
    purpose="14 000 so‘mlik orderga bir martalik 200 so‘m umumiy chegirma berish.",
    expected="Qator chegirmasi yo‘q. Orderga umumiy chegirma 200 so‘m bo‘lib, mahsulot miqdoriga ko‘paymaydi. Jami 13 800 so‘m; saqlash va qayta ochish natijalari mos.",
)
@pytest.mark.order_requires('test_002_stock', 'test_00_prepare_client')
def test_05_order_amount(workflow_order):
    run_order_amount(workflow_order)

@order_report_case(
    "Ikki qo‘lda chegirma va bepul bonus: jami 68 800", kind="Biznes testi",
    purpose="Har biri 7 000 so‘mdan 10 dona mahsulotga har dona uchun 100 so‘m, butun orderga yana 200 so‘m chegirma berish va 1 dona bepul bonus tanlash.",
    expected="70 000 − 1 000 − 200 = 68 800 so‘m. Bonus 1 dona, narxi va summasi 0. Ikkala chegirma, jami va bonus tanlovi saqlash hamda qayta ochishda mos.",
)
@pytest.mark.order_requires('test_002_stock', 'test_00_prepare_client', 'test_01_prepare_promotions')
def test_06_amounts_with_bonus(workflow_order):
    run_amounts_with_bonus(workflow_order)


@order_report_case(
    "N01 · Rejim almashgach bo‘sh chegirmani saqlash", kind="Biznes testi",
    purpose="14 000 so‘mlik qoralamada 10% chegirmani saqlash. Tahrirda foiz → summa → foiz o‘tkazib, yangi qiymat yozmasdan saqlash.",
    expected="Dastlab 1 400 so‘m chegirma saqlangan. Ikki marta rejim almashtirilgach shu IDda chegirma 0, jami 14 000 so‘m.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client", "test_02_prepare_margin")
def test_07_order_discount_mode_roundtrip(workflow_order):
    run_order_discount_mode_roundtrip(workflow_order)
