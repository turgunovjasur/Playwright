"""A2 order biznes flowlari: API precondition, keyin mustaqil UI caselar."""
import pytest

from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.quantity_discount import run_prepare_quantity_discount

from tests.regression.test_orders.setup_cases.bonus import run_business_setup
from tests.regression.test_orders.test_promotions.business_cases.quantity_discount import run_quantity_discount
from tests.regression.test_orders.test_promotions.business_cases.other_product_bonus import run_other_product_bonus
from tests.regression.test_orders.test_promotions.business_cases.bonus_and_discount import run_bonus_and_discount

pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group("promotions")]


from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)

@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    """Exact lookup → missing catalog create → saved ID/name verification."""
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, "promotions")

@price_setup_case
@pytest.mark.order_requires('test_000_catalog')
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    """Read saved prices → set missing own price → verify 7000."""
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, "promotions")

@stock_setup_case
@pytest.mark.order_requires('test_001_prices')
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    """Own posted documents → live UI physical/reserved/free stock."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, "promotions")

@order_report_case(
    "Bonus ma’lumotlarini tayyorlash · OB-00", kind="Tayyorlov",
    purpose="Order testlari uchun sotuv narxi va boshqa mahsulotdan bonusni tayyorlash.",
    expected="Narx 7 000 so‘m; 10 dona mahsulotga 1 dona boshqa mahsulot bonusi. Chegirma keyingi alohida tayyorlovda yaratiladi.",
)
@pytest.mark.order_requires('test_001_prices')
def test_00_prepare_promotions(business_baseline, business_promotions):
    run_business_setup(business_baseline, business_promotions)


@order_report_case(
    "10 dona mahsulotga 10% chegirma tayyorlash · OB-00A", kind="Tayyorlov",
    purpose="Faqat shu guruh uchun yangi ixtiyoriy A10 → 10% aksiyani yaratish va qayta o‘qish.",
    expected="Aksiya IDsi, bugundan boshlanadigan muddat, mahsulot, 10 dona sharti va 10% qiymati saqlangan. Umumiy API baseline o‘zgarmaydi.",
)
@pytest.mark.order_requires('test_001_prices')
def test_00a_prepare_discount(business_baseline, business_promotions, regression_case_dir):
    run_prepare_quantity_discount(business_baseline, business_promotions, regression_case_dir)


@pytest.mark.order_positive
@order_report_case(
    "10% skidkali order: saqlash va qayta ochish · OB-01", kind="Biznes testi",
    purpose="Chegirma hisoblanishi va order qayta ochilganda saqlanishini tekshirish.",
    expected="10 × 7 000 = 70 000; chegirma 7 000; jami 63 000 so‘m. Bonus tanlanmaydi.",
)
@pytest.mark.order_requires('test_002_stock', 'test_00a_prepare_discount')
def test_01_quantity_discount(promoted_order):
    run_quantity_discount(promoted_order)


@pytest.mark.order_positive
@order_report_case(
    "10 dona mahsulotga 1 dona bepul bonus · OB-02", kind="Biznes testi",
    purpose="Boshqa mahsulot bonusi bepul berilishi va saqlanishini tekshirish.",
    expected="Asosiy mahsulot 10 × 7 000 = 70 000 so‘m; boshqa mahsulotdan 1 dona bonus, bonus narxi va summasi 0.",
)
@pytest.mark.order_requires('test_002_stock', 'test_00_prepare_promotions', 'test_00a_prepare_discount')
def test_02_other_product_bonus(promoted_order):
    run_other_product_bonus(promoted_order)


@pytest.mark.order_positive
@order_report_case(
    "Bitta orderda bonus va 10% skidka · OB-03", kind="Biznes testi",
    purpose="Bonus va chegirma birga ishlashi, saqlash va qayta ochish natijalarini tekshirish.",
    expected="10 × 7 000 − 7 000 = 63 000 so‘m; boshqa mahsulotdan 1 dona bepul bonus.",
)
@pytest.mark.order_requires('test_002_stock', 'test_00_prepare_promotions', 'test_00a_prepare_discount')
def test_03_bonus_and_discount(promoted_order):
    run_bonus_and_discount(promoted_order)
