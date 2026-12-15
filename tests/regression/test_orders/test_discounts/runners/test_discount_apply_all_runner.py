"""SCN-022. Ikki mahsulotga umumiy foizli chegirma."""
import pytest

from tests.regression.test_orders.test_discounts.business_cases.apply_all import run_apply_all, run_check_saved_discount
from tests.regression.test_orders.setup_cases.margin import run_prepare_margin
from tests.regression.test_orders.setup_cases.mixed_unit_prices import run_mixed_prices
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    order_report_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_stock,
)

GROUP = "discount_apply_all"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@order_report_case(
    "KG va dona mahsulotlarini tayyorlash", kind="Tayyorlov",
    purpose="Ikkita alohida tovarning IDsi va o‘lchov birligini tekshirish.",
    expected="Birinchi mahsulot kg, ikkinchisi dona.",
)
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP, kg_goods=True)


@order_report_case(
    "KG va dona uchun narx turlarini tayyorlash", kind="Tayyorlov",
    purpose="KG narxini 1 000 so‘m qilib belgilash, dona mahsulotning narx turi va xona bog‘lanishini tekshirish.",
    expected="Dona mahsulotning alohida narx turi 1 500 so‘m.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    run_mixed_prices(business_baseline, catalog_data, regression_case_dir, GROUP, change_price=False)


@stock_setup_case
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP,
                      goods_on_balance="N", second_sale_product=True)


@order_report_case(
    "Alohida klientni tayyorlash", kind="Tayyorlov",
    purpose="Guruh klientini ish zonasiga biriktirish.",
    expected="Faol klient va xona bog‘lanishi tasdiqlangan.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose="apply-all", kind="discount", directory=regression_case_dir,
    )


@order_report_case(
    "17% chegirmani filial va ish zonasiga biriktirish", kind="Tayyorlov",
    purpose="Katalogdagi foiz, filial va xona bog‘lanishlarini tekshirish.",
    expected="Faol −17% tanlash mumkin.",
)
@pytest.mark.order_requires()
def test_00_prepare_margin(order_page, business_baseline, workflow_data, regression_case_dir):
    run_prepare_margin(order_page, business_baseline, workflow_data, regression_case_dir, percent="17")


@order_report_case(
    "Chegirmani tarqatishni rad etish va tasdiqlash", kind="Biznes testi",
    purpose="Faqat dona qatoriga 17% qo‘llab, Нет va Да yo‘llarini tekshirish.",
    expected="3 745 → 3 320 so‘m.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client", "test_00_prepare_margin")
def test_01_apply_all(workflow_order, catalog_data):
    run_apply_all(workflow_order, catalog_data)


@order_report_case(
    "Saqlangan buyurtmada ikkala qatorni tekshirish", kind="Biznes testi",
    purpose="View va Edit orqali foiz va qator summalarini o‘qish.",
    expected="1 245 + 2 075 = 3 320 so‘m.",
)
@pytest.mark.order_requires("test_01_apply_all")
def test_02_reopen_discount(workflow_order, catalog_data):
    run_check_saved_discount(workflow_order, catalog_data)
