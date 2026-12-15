"""Umumiy bonus limiti: 4 tayyorlov → 6 biznes qadami, qat’iy tartib."""
import pytest

from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)
from tests.regression.test_orders.test_limits.setup_cases.bonus_limit import run_prepare_price, run_prepare_client, run_prepare_action
from tests.regression.test_orders.test_limits.business_cases.bonus_limit import run_quota_order, run_release_limit

pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group("bonus_limit")]


from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)

@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    """Exact lookup → missing catalog create → saved ID/name verification."""
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, "bonus_limit")

@price_setup_case
@pytest.mark.order_requires('test_000_catalog')
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    """Read saved prices → set missing own price → verify 7000."""
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, "bonus_limit")

@stock_setup_case
@pytest.mark.order_requires('test_001_prices')
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    """Own posted documents → live UI physical/reserved/free stock."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, "bonus_limit")

@order_report_case(
    "Alohida 7 000 so‘mlik narx · OL-00", kind="Tayyorlov",
    purpose="Global bonus limitini boshqa aksiyalardan narx turi orqali ajratish.",
    expected="Own narx 7 000; oldingi narxlar va xona bog‘lanishlari saqlangan.",
)
@pytest.mark.order_requires('test_000_catalog')
def test_00_prepare_price(business_baseline, bonus_limit_data, regression_case_dir):
    run_prepare_price(business_baseline, bonus_limit_data, regression_case_dir)


@order_report_case(
    "Birinchi klient · OL-01", kind="Tayyorlov",
    purpose="Birinchi alohida klientni yaratish va xonaga biriktirish.",
    expected="Saved ID/nom va eski bog‘lanishlar saqlangan.",
)
@pytest.mark.order_requires()
def test_01_prepare_first_client(business_baseline, bonus_limit_data, regression_case_dir):
    run_prepare_client(business_baseline, bonus_limit_data, regression_case_dir, "first")


@order_report_case(
    "Ikkinchi klient · OL-02", kind="Tayyorlov",
    purpose="Boshqa alohida klientni yaratish va xonaga biriktirish.",
    expected="Birinchi klientdan farqli ID; eski bog‘lanishlar saqlangan.",
)
@pytest.mark.order_requires()
def test_02_prepare_second_client(business_baseline, bonus_limit_data, regression_case_dir):
    run_prepare_client(business_baseline, bonus_limit_data, regression_case_dir, "second")


@order_report_case(
    "Umumiy bonus limiti 2 · OL-03", kind="Tayyorlov",
    purpose="10 dona uchun boshqa mahsulotdan1 bonus, ikki klientga umumiy limit 2.",
    expected="Ixtiyoriy cyclic aksiya; own narx turi; bonusning alohida max_value chegarasi yo‘q.",
)
@pytest.mark.order_requires('test_00_prepare_price')
def test_03_prepare_action(business_baseline, bonus_limit_data, regression_case_dir):
    run_prepare_action(business_baseline, bonus_limit_data, regression_case_dir)


@order_report_case(
    "Birinchi klient birinchi bonusni oladi · OL-04", kind="Biznes testi",
    purpose="10 dona, 70 000 so‘mlik Новый order va bepul bonus 1.",
    expected="Counter 0→1; Save/View/Edit mos; kamida 40 dona mahsulot va2 bonus mavjud.",
)
@pytest.mark.order_requires('test_002_stock', 'test_03_prepare_action', 'test_01_prepare_first_client')
def test_04_first_client_uses_bonus(first_limit_order, regression_case_dir):
    run_quota_order(first_limit_order, regression_case_dir, key="first", quantity=10, used_before=0, used_after=1, bonus_expected=True, status="Новый", initial_stock=True)


@order_report_case(
    "Ikkinchi klient faqat qolgan bonusni oladi · OL-05", kind="Biznes testi",
    purpose="20 dona, 140 000 so‘mlik Новый orderga global qoldiq sabab faqat1 bonus.",
    expected="Preview 1; saved bonus 1 bepul; counter 1→2.",
)
@pytest.mark.order_requires('test_04_first_client_uses_bonus', 'test_02_prepare_second_client')
def test_05_second_client_uses_remaining(second_limit_order, regression_case_dir):
    run_quota_order(second_limit_order, regression_case_dir, key="second", quantity=20, used_before=1, used_after=2, bonus_expected=True, status="Новый")


@order_report_case(
    "Limit tugadi: birinchi klient · OL-06", kind="Biznes testi",
    purpose="Birinchi klient yangi orderida shu aksiya taklif qilinmaydi.",
    expected="10 dona, 70 000 so‘m Draft; bonus 0; counter 2 qoladi; qayta ochish mos.",
)
@pytest.mark.order_requires('test_002_stock', 'test_05_second_client_uses_remaining')
def test_06_first_client_exhausted(first_limit_order, regression_case_dir):
    run_quota_order(first_limit_order, regression_case_dir, key="exhausted_first", quantity=10, used_before=2, used_after=2, bonus_expected=False, status="Черновик")


@order_report_case(
    "Limit tugadi: ikkinchi klient · OL-07", kind="Biznes testi",
    purpose="Umumiy cheklov ikkinchi klientga ham ishlaydi.",
    expected="10 dona, 70 000 so‘m Draft; bonus 0; counter 2 qoladi; qayta ochish mos.",
)
@pytest.mark.order_requires('test_002_stock', 'test_05_second_client_uses_remaining')
def test_07_second_client_exhausted(second_limit_order, regression_case_dir):
    run_quota_order(second_limit_order, regression_case_dir, key="exhausted_second", quantity=10, used_before=2, used_after=2, bonus_expected=False, status="Черновик")


@order_report_case(
    "Bekor qilish bonus limitini qaytaradi · OL-08", kind="Biznes testi",
    purpose="Birinchi klientning aynan shu Новый orderini bekor qilish.",
    expected="SameID Отменен; counter 2→1.",
)
@pytest.mark.order_requires('test_05_second_client_uses_remaining')
def test_08_cancel_releases_limit(first_limit_order, regression_case_dir):
    run_release_limit(first_limit_order, regression_case_dir)


@order_report_case(
    "Bo‘shagan bonusni boshqa klient qayta oladi · OL-09", kind="Biznes testi",
    purpose="Ikkinchi klient yangi 20 dona orderda qaytgan1 bonusni oladi.",
    expected="140000 so‘m, bonus 1 bepul; counter 1→2; Save/View/Edit mos.",
)
@pytest.mark.order_requires('test_002_stock', 'test_08_cancel_releases_limit')
def test_09_second_client_reuses_limit(second_limit_order, regression_case_dir):
    run_quota_order(second_limit_order, regression_case_dir, key="reused_second", quantity=20, used_before=1, used_after=2, bonus_expected=True, status="Новый")
