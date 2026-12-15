"""TMZ limiti: mahsulot/klient/kirim/limit → order 6+4 → cancel 6 → edit 4→10."""
import pytest

from tests.regression.test_orders.helpers.reporting import order_report_case

from tests.regression.test_orders.test_limits.setup_cases.product_limit import (
    run_prepare_product, run_prepare_client, run_prepare_stock, run_prepare_limit,
)
from tests.regression.test_orders.test_limits.business_cases.product_limit import (
    run_create_limit_order, run_cancel_first_limit_order, run_reuse_released_product_limit,
)

pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group("product_limit")]


@order_report_case(
    "TMZ limiti uchun alohida mahsulot · OPL-00", kind="Tayyorlov",
    purpose="Boshqa guruhlar limitiga ta’sir qilmasdan, faqat shu test uchun mahsulot yaratish.",
    expected="Yangi mahsulot IDsi, nomi va kodi saqlangan; sotuv narxi 7 000 so‘m.",
)
@pytest.mark.order_requires()
def test_00_prepare_product(business_baseline, product_limit_data, regression_case_dir):
    run_prepare_product(business_baseline, product_limit_data, regression_case_dir)


@order_report_case(
    "TMZ limiti orderlari uchun alohida klient · OPL-01", kind="Tayyorlov",
    purpose="Ikki order uchun bitta yangi klient yaratib test ish zonasiga biriktirish.",
    expected="Klientning saved IDsi va xona bog‘lanishi mos; oldingi bog‘lanishlar saqlangan.",
)
@pytest.mark.order_requires()
def test_01_prepare_client(business_baseline, product_limit_data, regression_case_dir):
    run_prepare_client(business_baseline, product_limit_data, regression_case_dir)


@order_report_case(
    "TMZ limiti mahsulotidan 20 dona kirim · OPL-02", kind="Tayyorlov",
    purpose="Test mahsuloti uchun asosiy omborga alohida kirim yaratish va o‘tkazish.",
    expected="Kirim IDsi va posted holati tasdiqlangan; UI’da 20 dona fizik va erkin qoldiq, rezerv 0.",
)
@pytest.mark.order_requires('test_00_prepare_product', 'test_01_prepare_client')
def test_02_prepare_stock(product_limit_order, regression_case_dir):
    run_prepare_stock(product_limit_order, regression_case_dir)


@order_report_case(
    "Test xonasi va mahsulotiga kunlik 10 dona limit · OPL-03", kind="Tayyorlov",
    purpose="Aynan test mahsuloti, ish zonasi va kun uchun limitni UI orqali saqlash.",
    expected="Qayta ochilgan limitda nom, xona, sanalar, Ежедневный turi va 10 dona mos. Bu qadam limitdan oshishni rad etishni tekshirmaydi.",
)
@pytest.mark.order_requires('test_00_prepare_product', 'test_01_prepare_client')
def test_03_prepare_limit(product_limit_order, regression_case_dir):
    run_prepare_limit(product_limit_order, regression_case_dir)


@order_report_case(
    "Birinchi order: 6 dona va 42 000 so‘m · OPL-04", kind="Biznes testi",
    purpose="Kunlik 10 dona limit sozlangan mahsulotdan birinchi Новый orderni yaratish.",
    expected="6 × 7 000 = 42 000; bonus va chegirma yo‘q. Save/view/reopen mos, rezerv 0→6; fizik qoldiq o‘zgarmaydi.",
)
@pytest.mark.order_requires('test_02_prepare_stock', 'test_03_prepare_limit')
def test_04_first_order_six(product_limit_order, regression_case_dir):
    run_create_limit_order(product_limit_order, regression_case_dir,
                           key="first", quantity=6, reserved_before=0, reserved_after=6)


@order_report_case(
    "Ikkinchi order: 4 dona; jami rezerv 10 · OPL-05", kind="Biznes testi",
    purpose="Shu klient, xona va kunda yana 4 dona mahsulotli alohida order yaratish.",
    expected="Ikkinchi order 28 000 so‘m, saved ID va miqdor mos. Ikkala orderning jami rezervi 6+4=10; fizik qoldiq o‘zgarmaydi.",
)
@pytest.mark.order_requires('test_04_first_order_six')
def test_05_second_order_four(product_limit_order, regression_case_dir):
    run_create_limit_order(product_limit_order, regression_case_dir,
                           key="second", quantity=4, reserved_before=6, reserved_after=10)


@order_report_case(
    "Birinchi order bekor: rezervda 4 dona qoladi · OPL-06", kind="Biznes testi",
    purpose="Aynan birinchi 6 donali orderni bekor qilib ikkinchi order rezervini saqlash.",
    expected="Birinchi order Отменен. Jami rezerv 10→4; 6 dona erkin qoldiqqa qaytadi, fizik qoldiq o‘zgarmaydi.",
)
@pytest.mark.order_requires('test_05_second_order_four')
def test_06_cancel_first_order(product_limit_order, regression_case_dir):
    run_cancel_first_limit_order(product_limit_order, regression_case_dir)


@order_report_case(
    "Bekor qilishdan keyin ikkinchi order 4→10 · OPL-07", kind="Biznes testi",
    purpose="Birinchi order bekor qilingach ikkinchi order miqdorini 10 donaga oshirib saqlash.",
    expected="Ayni ikkinchi order 10 dona va 70 000 so‘m; Save/view/reopen mos, rezerv yana 10. Bu musbat oqim limitdan ortiq miqdorni rad etish yoki used-limit hisoblagichini tasdiqlamaydi.",
)
@pytest.mark.order_requires('test_06_cancel_first_order')
def test_07_reuse_released_limit(product_limit_order, regression_case_dir):
    run_reuse_released_product_limit(product_limit_order, regression_case_dir)
