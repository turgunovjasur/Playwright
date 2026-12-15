"""SCN-017. Qo‘lda va Excel’dan kiritilgan tovar uchun A5→B1 bonusi."""

import pytest

from tests.regression.test_orders.test_promotions.business_cases.excel_import_promotion import (
    run_direct_entry_control, run_promotion_after_excel_import, run_saved_excel_bonus,
)
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)
from tests.regression.test_orders.test_promotions.setup_cases.excel_import_promotion import run_prepare_import_promotion

GROUP = "excel_import_promotion"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "Import mahsulotiga boshlang‘ich narx belgilash", kind="Tayyorlov",
    purpose="Guruh mahsulotlariga 1 000 so‘mlik narx belgilash.",
    expected="Katalogdagi narx 1 000 so‘m.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP, initial_price=1000)


@order_report_case(
    "Import va bonus uchun ombor qoldig‘i", kind="Tayyorlov",
    purpose="Sotuv mahsulotidan balansdan tashqari, bonus mahsulotidan balansdagi kirimni o‘tkazish.",
    expected="Har ikki mahsulotdan 18 donadan mavjud, rezerv 0.",
)
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP, goods_on_balance="N")


@order_report_case(
    "Excel import uchun klient tayyorlash", kind="Tayyorlov",
    purpose="Guruh klientini ish zonasiga biriktirish.",
    expected="Faol klientning IDsi va xona bog‘lanishi tasdiqlangan.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose="excel-import", kind="promotion", directory=regression_case_dir,
    )


@order_report_case(
    "5 dona xaridga 1 dona bonus", kind="Tayyorlov",
    purpose="Guruhning sotuv va bonus mahsulotlari uchun aksiya tayyorlash.",
    expected="Aksiya faol, miqdor chegarasi 5 dona va sovg‘a 1 dona.",
)
@pytest.mark.order_requires("test_001_prices")
def test_01_prepare_promotion(business_baseline, workflow_data, regression_case_dir):
    run_prepare_import_promotion(business_baseline, workflow_data, regression_case_dir)


@order_report_case(
    "Nazorat qoralamasini bank o‘tkazmasi bilan saqlash", kind="Biznes testi",
    purpose="Guruh klienti uchun mahsulotni qo‘lda kiritib, chegirmalar va «Перечисление» bilan qoralama saqlash.",
    expected="Qoralamaning o‘z IDsi va TTN raqami bor, qayta ochilganda jami 4 300 so‘m.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client", "test_01_prepare_promotion")
def test_02_direct_entry_control(workflow_order):
    run_direct_entry_control(workflow_order)


@order_report_case(
    "Excel importidan keyin saqlashdan oldin bonus tanlash", kind="Biznes testi",
    purpose="Saqlangan qoralamani tahrirlashga ochish, tovar qatorini olib tashlash, 3 donani Excel’dan import qilib 5 taga oshirish va chegirmalarni kiritish.",
    expected="Qator 4 500 so‘m, bank o‘tkazmali order 4 300 so‘m. Tahrirni saqlashdan oldin guruh aksiyasi chiqadi va 1 dona bonus tanlanadi.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client", "test_01_prepare_promotion", "test_02_direct_entry_control")
def test_03_promotion_after_excel_import(workflow_order, catalog_data):
    run_promotion_after_excel_import(workflow_order, product_code=catalog_data["goods"]["code"])


@order_report_case(
    "Excel’dan 5 dona yuklab bonus bilan saqlash", kind="Biznes testi",
    purpose="Yangi buyurtmaga fayldan 5 dona import qilish, 1 dona bonus tanlash va qoralamani TTN orqali qayta ochish.",
    expected="Tovar 5 × 1 000 so‘m, aksiya qatorida 1 dona bepul bonus, buyurtma jami 5 000 so‘m.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client", "test_01_prepare_promotion")
def test_04_saved_excel_bonus(workflow_order, catalog_data):
    run_saved_excel_bonus(workflow_order, product_code=catalog_data["goods"]["code"])
