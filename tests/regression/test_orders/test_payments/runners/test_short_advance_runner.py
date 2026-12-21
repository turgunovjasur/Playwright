import pytest

from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)
from tests.regression.test_orders.test_payments.business_cases.multiple_orders import (
    run_shortfall_order, run_shortfall_payment, run_shortfall_allocation,
)

GROUP = "short_advance"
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
    """1. Kirim qilish. 2. 3 dona erkin qoldiqni tekshirish."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "Ikki qarz uchun alohida mijoz", kind="Tayyorlov",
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
    "Birinchi buyurtma bo‘yicha 7 000 so‘m qarz", kind="Biznes testi",
    purpose="Nol balansli mijozga bir dona sotish va buyurtmani arxivlash.",
    expected="Faqat birinchi buyurtmada 7 000 so‘m qarz bor. Avans 0.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_01_first(workflow_order):
    """1. Bir dona sotish. 2. Mijoz qarzini tekshirish."""
    run_shortfall_order(workflow_order, first=True)


@order_report_case(
    "Ikkinchi buyurtma bilan jami qarz 21 000 so‘m", kind="Biznes testi",
    purpose="Shu mijozga yana ikki dona sotib, alohida buyurtmani arxivlash.",
    expected="Ikki alohida ID bo‘yicha 7 000 va 14 000 so‘m qarz, avans 0.",
)
@pytest.mark.order_requires("test_01_first")
def test_02_second(workflow_order):
    """1. Ikki dona sotish. 2. Ikkala qarzni ID bo‘yicha ajratish."""
    run_shortfall_order(workflow_order, first=False)


@order_report_case(
    "21 000 so‘m qarz uchun 20 500 so‘m kirim", kind="Biznes testi",
    purpose="Bitta kirimni avtomatik taqsimlamasdan o‘tkazish.",
    expected="Ikkala qarz saqlangan. Avans 20 500, saldo −500 so‘m.",
)
@pytest.mark.order_requires("test_02_second")
def test_03_payment(workflow_order):
    """1. Kirimni o‘tkazish. 2. Avans va qarzlarni o‘qish."""
    run_shortfall_payment(workflow_order)


@order_report_case(
    "Birinchi qarzni to‘liq yopish", kind="Biznes testi",
    purpose="Avansdan 7 000 so‘mni faqat birinchi buyurtmaga ajratish.",
    expected="Ikkinchi qarz 14 000, erkin avans 13 500 so‘m.",
)
@pytest.mark.order_requires("test_03_payment")
def test_04_settle_first(workflow_order):
    """1. Birinchi qarzni yopish. 2. Ikkinchi qarz va avansni tekshirish."""
    run_shortfall_allocation(workflow_order, first=True)


@order_report_case(
    "Avans yetmaganda faqat ikkinchi buyurtmada 500 so‘m qolishi", kind="Biznes testi",
    purpose="Qolgan 13 500 so‘mni ikkinchi buyurtmaga ajratib, ikkala kartani va qarzlarni qayta o‘qish.",
    expected="Birinchi qarz 0, ikkinchisi 500 so‘m. Erkin va band avans 0, saldo −500 so‘m.",
)
@pytest.mark.order_requires("test_04_settle_first")
def test_05_settle_second(workflow_order):
    """1. Qolgan avansni ishlatish. 2. Har ikki buyurtma va qoldiqni tekshirish."""
    run_shortfall_allocation(workflow_order, first=False)
