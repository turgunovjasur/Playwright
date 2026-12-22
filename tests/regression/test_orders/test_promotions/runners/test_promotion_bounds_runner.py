"""SCN-055. 3–5 dona uchun ixtiyoriy bonus."""
import pytest

from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)
from tests.regression.test_orders.test_promotions.setup_cases.promotion_bounds import run_prepare_bounds
from tests.regression.test_orders.test_promotions.business_cases.promotion_bounds import (
    run_quantity_range, run_amount_range, run_cyclic_bonus,
)

GROUP = "promotion_bounds"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    """1. Alohida tovar yaratish. 2. Kodi va IDsi bilan qayta o‘qish."""
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "100 USD sotuv narxini belgilash", kind="Tayyorlov",
    purpose="Guruh tovariga AQSH dollari narx turini qo‘llash.",
    expected="Katalogda aynan shu narx turida 100 USD.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    """1. Narx belgilash. 2. Katalogdan tekshirish."""
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP, initial_price=100, usd=True)


@stock_setup_case
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    """1. Kirimni o‘tkazish. 2. Ombordagi mavjud va erkin qoldiqni solishtirish."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "Guruh uchun alohida mijoz", kind="Tayyorlov",
    purpose="Mijozni yaratish va savdo zonasiga ulash.",
    expected="Yagona faol mijoz shu zonada mavjud.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    """1. Mijozni tayyorlash. 2. Ish zonasini tekshirish."""
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose=GROUP, kind="sale", directory=regression_case_dir,
    )


@order_report_case(
    "Uchta ixtiyoriy aksiyani tayyorlash", kind="Tayyorlov",
    purpose="Guruh tovari, narx turi va ish zonasi uchun alohida aksiyalarni yaratish.",
    expected="Miqdor, summa va siklik shartlar hamda mukofotlar qayta o‘qilganda mos.",
)
@pytest.mark.order_requires("test_001_prices")
def test_00_prepare_actions(business_baseline, workflow_data, regression_case_dir):
    """1. Aksiyalarni saqlash. 2. Shart va amal qilish doirasini tekshirish."""
    run_prepare_bounds(business_baseline, workflow_data, regression_case_dir)


@order_report_case(
    "3–5 dona uchun ixtiyoriy bonus", kind="Biznes testi",
    purpose="2, 3, 5, 6 va yana 3 dona bilan imtiyoz chegaralarini tekshirish.",
    expected="Bonuslar 0, 1, 1, 0, 1. Saqlangan bonus bepul.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client", "test_00_prepare_actions")
def test_01_quantity_range(workflow_order):
    """1. Ikki chegarani tekshirish. 2. Bonusni qayta tanlab saqlash."""
    run_quantity_range(workflow_order)


@order_report_case(
    "300–500 USD uchun 10 foiz chegirma", kind="Biznes testi",
    purpose="200, 300, 500, 600 va yana 300 USD qiymatlarida aksiyani tanlash.",
    expected="Jami 200, 270, 450, 600 va 270 USD. Bonus qatori yo‘q.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client", "test_00_prepare_actions")
def test_02_amount_range(workflow_order):
    """1. Chegirmani oralig‘ida va tashqarisida tekshirish. 2. Qator summasini tekshirish."""
    run_amount_range(workflow_order)


@order_report_case(
    "Har uch donaga bir bonus va rezervni tiklash", kind="Biznes testi",
    purpose="2, 3, 5, 6 dona uchun bonusni, bekor qilish va tiklashni tekshirish.",
    expected="Oltita tovar va ikki bonus bir marta band qilinadi. Qoralamada ikkala rezerv nol.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client", "test_00_prepare_actions")
def test_03_cyclic_bonus(workflow_order):
    """1. Bonusni qayta hisoblash. 2. Tovar va bonus rezervlarini tekshirish."""
    run_cyclic_bonus(workflow_order)
