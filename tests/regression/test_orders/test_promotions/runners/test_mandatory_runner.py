"""Majburiy aksiyalar: narx tayyorlovi → ikki aksiya → shartlar → chegaralar."""
import pytest

from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)
from tests.regression.test_orders.test_promotions.setup_cases.mandatory import run_prepare_prices as run_prepare_mandatory_prices, run_prepare_action
from tests.regression.test_orders.test_promotions.business_cases.mandatory_conditions import run_pair, run_payment_change, run_threshold, run_price_change

pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group('mandatory')]


from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)

@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    """Exact lookup → missing catalog create → saved ID/name verification."""
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, "mandatory")

@price_setup_case
@pytest.mark.order_requires('test_000_catalog')
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    """Read saved prices → set missing own price → verify 7000."""
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, "mandatory")

@stock_setup_case
@pytest.mark.order_requires('test_001_prices')
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    """Own posted documents → live UI physical/reserved/free stock."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, "mandatory")

@order_report_case(
    "Ikkita alohida UZS narx turi · OM-00", kind="Tayyorlov",
    purpose="Majburiy aksiyalarni boshqa testlardan narx turi orqali ajratish.",
    expected="Ikkita yangi narx turi xonaga biriktiriladi; narx 7 000. Oldingi narxlar va bog‘lanishlar saqlanadi.",
)
@pytest.mark.order_requires('test_000_catalog')
def test_00_prepare_prices(business_baseline, mandatory_data, regression_case_dir):
    run_prepare_mandatory_prices(business_baseline, mandatory_data, regression_case_dir)


@order_report_case(
    "Bank/P1 uchun majburiy A10 → B1 · OM-01", kind="Tayyorlov",
    purpose="Faqat Bank va birinchi yangi narx turida ishlaydigan majburiy bonus yaratish.",
    expected="Saved forced=Y, A10→B1, Bank payment va P1 narx identitylari mos.",
)
@pytest.mark.order_requires('test_00_prepare_prices')
def test_01_prepare_bank_action(business_baseline, mandatory_data, regression_case_dir):
    run_prepare_action(business_baseline, mandatory_data, regression_case_dir, 'bank')


@order_report_case(
    "Terminal/P2 uchun majburiy A10 → B1 · OM-02", kind="Tayyorlov",
    purpose="Faqat Terminal va ikkinchi yangi narx turida ishlaydigan majburiy bonus yaratish.",
    expected="Saved forced=Y, A10→B1, Terminal payment va P2 narx identitylari mos.",
)
@pytest.mark.order_requires('test_00_prepare_prices')
def test_02_prepare_terminal_action(business_baseline, mandatory_data, regression_case_dir):
    run_prepare_action(business_baseline, mandatory_data, regression_case_dir, 'terminal')


@order_report_case(
    "Bank + narx-1: B1 avtomatik · OM-03", kind="Biznes testi",
    purpose="Mos juftlikda majburiy Bank aksiyasi avtomatik qo‘llanishini tekshirish.",
    expected="10 × 7 000 = 70 000; Bank aksiyasidan boshqa mahsulot B1, narxi 0. Save/view/reopen mos.",
)
@pytest.mark.order_requires('test_002_stock', 'test_01_prepare_bank_action')
def test_03_bank_matching(mandatory_order):
    run_pair(mandatory_order, 'bank', 'bank', 'bank')


@order_report_case(
    "Terminal + narx-1: bonus yo‘q · OM-04", kind="Biznes testi",
    purpose="Payment yoki narxi mos bo‘lmagan majburiy aksiyalar bonus bermasligini tekshirish.",
    expected="70 000; saqlangan bonus yo‘q. Payment Terminal, narx-1 saqlanadi.",
)
@pytest.mark.order_requires('test_002_stock', 'test_01_prepare_bank_action', 'test_02_prepare_terminal_action')
def test_04_terminal_wrong_price(mandatory_order):
    run_pair(mandatory_order, 'bank', 'terminal', None)


@order_report_case(
    "Terminal + narx-2: B1 avtomatik · OM-05", kind="Biznes testi",
    purpose="Mos juftlikda aynan Terminal aksiyasi avtomatik qo‘llanishini tekshirish.",
    expected="70 000; Terminal aksiyasidan B1, narxi 0. Bank aksiyasi olinmaydi.",
)
@pytest.mark.order_requires('test_002_stock', 'test_02_prepare_terminal_action')
def test_05_terminal_matching(mandatory_order):
    run_pair(mandatory_order, 'terminal', 'terminal', 'terminal')


@order_report_case(
    "Bank + narx-2: bonus yo‘q · OM-06", kind="Biznes testi",
    purpose="Bank va ikkinchi narx turida ikkala aksiya sharti ham mos emasligini tekshirish.",
    expected="70 000; saved bonus yo‘q. Bank va narx-2 saqlanadi.",
)
@pytest.mark.order_requires('test_002_stock', 'test_01_prepare_bank_action', 'test_02_prepare_terminal_action')
def test_06_bank_wrong_price(mandatory_order):
    run_pair(mandatory_order, 'terminal', 'bank', None)


@order_report_case(
    "Payment o‘zgarganda bonus qayta hisoblanadi · OM-07", kind="Biznes testi",
    purpose="Bank → Terminal → Bank holatlarini bitta orderda saqlash.",
    expected="B1 → bonus yo‘q → B1; jami 70 000, order ID o‘zgarmaydi.",
)
@pytest.mark.order_requires('test_002_stock', 'test_01_prepare_bank_action', 'test_02_prepare_terminal_action')
def test_07_payment_change(mandatory_order):
    run_payment_change(mandatory_order)


@order_report_case(
    "10 → 9 → 10 dona: bonus chegarasi · OM-08", kind="Biznes testi",
    purpose="Majburiy bonus threshold ostiga tushganda yo‘qolishi va qaytishini tekshirish.",
    expected="10 dona: 70 000 + B1; 9 dona: 63 000, bonus yo‘q; 10 dona: B1 qaytadi. Har holat saqlanadi.",
)
@pytest.mark.order_requires('test_002_stock', 'test_01_prepare_bank_action')
def test_08_quantity_threshold(mandatory_order):
    run_threshold(mandatory_order)


@order_report_case(
    "Narx turi o‘zgarganda bonus qayta hisoblanadi · OM-09", kind="Biznes testi",
    purpose="Bank payment bilan narx-1 → narx-2 → narx-1 holatlarini saqlash.",
    expected="B1 → bonus yo‘q → B1; 70 000 va order ID saqlanadi.",
)
@pytest.mark.order_requires('test_002_stock', 'test_01_prepare_bank_action', 'test_02_prepare_terminal_action')
def test_09_price_change(mandatory_order):
    run_price_change(mandatory_order)
