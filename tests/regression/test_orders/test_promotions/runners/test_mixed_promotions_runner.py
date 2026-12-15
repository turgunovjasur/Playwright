"""Majburiy B1 va ixtiyoriy 10% aksiyasi: alohida tayyorlov va qat’iy UI ketma-ketlik."""
import pytest

from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)

from tests.regression.test_orders.test_promotions.setup_cases.mixed_promotions import (
    run_prepare_price, run_prepare_mandatory_bonus, run_prepare_optional_discount,
)
from tests.regression.test_orders.test_promotions.business_cases.mixed_promotions import run_toggle_discount, run_quantity_boundary

pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group("mixed_promotions")]


from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)

@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    """Exact lookup → missing catalog create → saved ID/name verification."""
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, "mixed_promotions")

@price_setup_case
@pytest.mark.order_requires('test_000_catalog')
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    """Read saved prices → set missing own price → verify 7000."""
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, "mixed_promotions")

@stock_setup_case
@pytest.mark.order_requires('test_001_prices')
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    """Own posted documents → live UI physical/reserved/free stock."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, "mixed_promotions")

@order_report_case(
    "Birgalikdagi aksiyalar uchun alohida narx · OM-00", kind="Tayyorlov",
    purpose="Majburiy bonus va ixtiyoriy chegirmani boshqa aksiyalardan yangi narx turi orqali ajratish.",
    expected="Yangi UZS narx turi va mahsulot narxi 7 000; xona bog‘lanishi mos, oldingi narxlar saqlangan. Перечисление to‘lov turi mavjud.",
)
@pytest.mark.order_requires('test_000_catalog')
def test_00_prepare_price(business_baseline, mixed_promotions_data, regression_case_dir):
    run_prepare_price(business_baseline, mixed_promotions_data, regression_case_dir)


@order_report_case(
    "10 donaga 1 majburiy bonus · OM-01", kind="Tayyorlov",
    purpose="Faqat guruhning narx turi va Bank to‘lovi uchun A10→B1 majburiy aksiyani yaratish.",
    expected="Aksiya IDsi, forced=Y, 10 dona sharti va boshqa mahsulotdan 1 dona bonus saved modelda mos.",
)
@pytest.mark.order_requires('test_00_prepare_price')
def test_01_prepare_mandatory_bonus(business_baseline, mixed_promotions_data, regression_case_dir):
    run_prepare_mandatory_bonus(business_baseline, mixed_promotions_data, regression_case_dir)


@order_report_case(
    "10 donaga ixtiyoriy 10% chegirma · OM-02", kind="Tayyorlov",
    purpose="Majburiy bonus bilan bir xil narx va Bank shartida ishlaydigan alohida ixtiyoriy chegirma yaratish.",
    expected="Saved aksiya forced=N; mahsulot sharti 10 dona, chegirma 10%; narx va payment IDlari mos.",
)
@pytest.mark.order_requires('test_00_prepare_price')
def test_02_prepare_optional_discount(business_baseline, mixed_promotions_data, regression_case_dir):
    run_prepare_optional_discount(business_baseline, mixed_promotions_data, regression_case_dir)


@order_report_case(
    "Chegirma ON/OFF/ON; majburiy bonus qoladi · OM-03", kind="Biznes testi",
    purpose="10 donali orderda majburiy bonusga tegmasdan ixtiyoriy chegirmani yoqish, o‘chirish va qayta yoqish.",
    expected="Ayni orderda jami 63 000→70 000→63 000. Har Save/viewda 1 dona bepul majburiy bonus saqlanadi; yakuniy reopenda chegirma tanlangan.",
)
@pytest.mark.order_requires('test_002_stock', 'test_01_prepare_mandatory_bonus', 'test_02_prepare_optional_discount')
def test_03_toggle_discount(mixed_order):
    run_toggle_discount(mixed_order)


@order_report_case(
    "9→10 dona: jami bir xil, tarkib o‘zgaradi · OM-04", kind="Biznes testi",
    purpose="Aksiya chegarasidan past 9 dona orderni saqlab, shu orderni 10 donaga oshirish va ixtiyoriy chegirmani tanlash.",
    expected="9 dona: jami 63 000, chegirma 0, bonus 0. 10 dona: jami 63 000, chegirma 7 000, bepul B1. Saved ID, miqdor, chegirma va bonus alohida tekshiriladi.",
)
@pytest.mark.order_requires('test_002_stock', 'test_01_prepare_mandatory_bonus', 'test_02_prepare_optional_discount')
def test_04_quantity_boundary(mixed_order):
    run_quantity_boundary(mixed_order)
