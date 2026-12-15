"""Order to'lovlari: tayyorlovdan keyingi ikkita mustaqil biznes case."""
import pytest

from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.quantity_discount import run_prepare_quantity_discount

from tests.regression.test_orders.setup_cases.bonus import run_business_setup
from tests.regression.test_orders.setup_cases.payment_clients import (
    run_ordinary_payment_client, run_promoted_payment_client,
)
from tests.regression.test_orders.test_payments.business_cases.partial_full_payment import run_partial_full_payment
from tests.regression.test_orders.test_payments.business_cases.promoted_order_payment import run_promoted_order_payment

pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group("payments")]


from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)

@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    """Exact lookup → missing catalog create → saved ID/name verification."""
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, "payments")

@price_setup_case
@pytest.mark.order_requires('test_000_catalog')
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    """Read saved prices → set missing own price → verify 7000."""
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, "payments")

@stock_setup_case
@pytest.mark.order_requires('test_001_prices')
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    """Own posted documents → live UI physical/reserved/free stock."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, "payments")

@order_report_case(
    "To‘lov testlari uchun bonus · OP-00", kind="Tayyorlov",
    purpose="To‘lov guruhi uchun alohida bonus yaratish va saqlangan shartini tekshirish.",
    expected="10 dona mahsulotga 1 dona boshqa mahsulot bonusi; narx 7 000. Chegirma keyingi alohida tayyorlovda yaratiladi.",
)
@pytest.mark.order_requires('test_001_prices')
def test_00_prepare_promotions(business_baseline, business_promotions):
    run_business_setup(business_baseline, business_promotions)


@order_report_case(
    "10 dona mahsulotga 10% chegirma tayyorlash · OP-00A", kind="Tayyorlov",
    purpose="Faqat shu guruh uchun yangi ixtiyoriy A10 → 10% aksiyani yaratish va qayta o‘qish.",
    expected="Aksiya IDsi, bugundan boshlanadigan muddat, mahsulot, 10 dona sharti va 10% qiymati saqlangan. Umumiy API baseline o‘zgarmaydi.",
)
@pytest.mark.order_requires('test_001_prices')
def test_00a_prepare_discount(business_baseline, business_promotions, regression_case_dir):
    run_prepare_quantity_discount(business_baseline, business_promotions, regression_case_dir)


@order_report_case(
    "Oddiy to‘lov uchun alohida klient · OP-01", kind="Tayyorlov",
    purpose="Klient yaratish, qayta o‘qish va mavjud xonaga bog‘lash.",
    expected="Yangi klient aktiv; xonaga biriktirilgan; oldingi xona bog‘lanishlari saqlangan.",
)
@pytest.mark.order_requires()
def test_01_prepare_ordinary_client(business_baseline, payment_clients, regression_case_dir):
    run_ordinary_payment_client(business_baseline, payment_clients, regression_case_dir)


@order_report_case(
    "Aksiyali to‘lov uchun alohida klient · OP-02", kind="Tayyorlov",
    purpose="Aksiyali order uchun boshqa alohida klient yaratish va xonaga bog‘lash.",
    expected="Yangi klient aktiv; xonaga biriktirilgan; oldingi xona bog‘lanishlari saqlangan.",
)
@pytest.mark.order_requires()
def test_02_prepare_promoted_client(business_baseline, payment_clients, regression_case_dir):
    run_promoted_payment_client(business_baseline, payment_clients, regression_case_dir)


@order_report_case(
    "Oddiy order: jo‘natish → qisman → to‘liq to‘lov · ORD-BIZ-01", kind="Biznes testi",
    purpose="Orderni bevosita Черновик → Архив o‘tkazish va kirimdan ikki bosqichda qarzini yopish.",
    expected="2 × 7 000 = 14 000 so‘m; bitta kirim 14 000. 6 000 ajratilgach qarz va predoplata 8 000; yana 8 000 ajratilgach ikkalasi 0.",
)
@pytest.mark.order_requires('test_002_stock', 'test_01_prepare_ordinary_client')
def test_03_partial_full_payment(ordinary_payment_order):
    run_partial_full_payment(ordinary_payment_order)


@order_report_case(
    "Bonus + skidkali order: jo‘natish → qisman → to‘liq to‘lov · ORD-BIZ-04", kind="Biznes testi",
    purpose="Bonus va 10% skidkali orderni bevosita Черновик → Архив o‘tkazish va to‘lash.",
    expected="Order 63 000 so‘m va 1 dona bepul bonus; bitta kirim 63 000. 25 000 ajratilgach qarz va predoplata 38 000; yana 38 000 ajratilgach ikkalasi 0.",
)
@pytest.mark.order_requires('test_002_stock', 'test_00_prepare_promotions', 'test_00a_prepare_discount', 'test_02_prepare_promoted_client')
def test_04_promoted_order_payment(promoted_payment_order):
    run_promoted_order_payment(promoted_payment_order)
