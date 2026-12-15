"""Bonus+skidkali orderni to'lash va ikki bosqichda qaytarish."""
import pytest

from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.quantity_discount import run_prepare_quantity_discount
from tests.regression.test_orders.setup_cases.return_price import run_prepare_return_price
from tests.regression.test_orders.test_returns.setup_cases.return_stock import run_prepare_return_stock
from tests.regression.test_orders.setup_cases.workflows import run_returns_client,run_workflow_promotions
from tests.regression.test_orders.setup_cases.return_reason import run_prepare_reason
from tests.regression.test_orders.test_returns.business_cases.promoted_return import run_create_promoted_order,run_ship_order,run_pay_order,run_partial_return,run_remaining_return
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group("returns")]

from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)

@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    """Exact lookup → missing catalog create → saved ID/name verification."""
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, "returns")

@price_setup_case
@pytest.mark.order_requires('test_000_catalog')
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    """Read saved prices → set missing own price → verify 7000."""
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, "returns")

@stock_setup_case
@pytest.mark.order_requires('test_001_prices')
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    """Own posted documents → live UI physical/reserved/free stock."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, "returns")

@order_report_case(
    "Qaytarish uchun alohida klient", kind="Tayyorlov",
    purpose="Qaytarish testlari uchun yangi klient yaratish va ish zonasiga biriktirish.",
    expected="Klient faol, ish zonasiga biriktirilgan va boshqa klientlarning bog‘lanishlari saqlangan.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline,workflow_data,regression_case_dir):
    run_returns_client(business_baseline,workflow_data,regression_case_dir)

@order_report_case(
    "Qaytarish uchun bonus aksiyasini tayyorlash", kind="Tayyorlov",
    purpose="10 dona mahsulot xaridiga boshqa mahsulotdan 1 dona bepul bonus aksiyasini tayyorlash.",
    expected="Bonus saqlangan. 10% chegirma keyingi alohida tayyorlovda yaratiladi.",
)
@pytest.mark.order_requires('test_001_prices')
def test_01_prepare_promotions(business_baseline,workflow_data):
    run_workflow_promotions(business_baseline,workflow_data)

@order_report_case(
    "10 dona mahsulotga 10% chegirma tayyorlash · OR-01A", kind="Tayyorlov",
    purpose="Faqat shu guruh uchun yangi ixtiyoriy A10 → 10% aksiyani yaratish va qayta o‘qish.",
    expected="Aksiya IDsi, bugundan boshlanadigan muddat, mahsulot, 10 dona sharti va 10% qiymati saqlangan. Umumiy API baseline o‘zgarmaydi.",
)
@pytest.mark.order_requires('test_001_prices')
def test_01a_prepare_discount(business_baseline, workflow_data, regression_case_dir):
    run_prepare_quantity_discount(business_baseline, workflow_data.setdefault("promotions", {}), regression_case_dir)

@order_report_case(
    "Возврат narx turini biriktirish", kind="Tayyorlov",
    purpose="Qaytarish formasiga kerakli tizim narx turini filial va ish zonasiga ulash.",
    expected="Aynan Возврат narx turi filial va ish zonasiga biriktirilgan. Oldingi narx turlari va bog‘lanishlar saqlanadi.",
)
@pytest.mark.order_requires()
def test_02_prepare_return_price(business_baseline, workflow_data, regression_case_dir):
    run_prepare_return_price(business_baseline, workflow_data, regression_case_dir)

@order_report_case(
    "Qaytarish sababini tayyorlash", kind="Tayyorlov",
    purpose="Test uchun alohida faol qaytarish sababini yaratish.",
    expected="Saqlangan sabab ro‘yxatdan aynan nomi va kodi bilan topiladi.",
)
@pytest.mark.order_requires('test_00_prepare_client')
def test_03_prepare_reason(workflow_order):
    run_prepare_reason(workflow_order)

@order_report_case(
    "Qaytarish uchun ombor qoldig‘ini tayyorlash", kind="Tayyorlov",
    purpose="Ombordagi erkin qoldiqni tekshirish va yetishmagan qismini alohida kirim bilan to‘ldirish.",
    expected="Kamida 20 dona tovar va 2 dona bonus erkin. Kirimdan keyin qoldiq aynan qo‘shilgan miqdorga oshadi; avvalgi rezerv saqlanadi.",
)
@pytest.mark.order_requires('test_001_prices', 'test_00_prepare_client')
def test_03a_prepare_stock(workflow_order, regression_case_dir):
    run_prepare_return_stock(workflow_order, regression_case_dir)

@order_report_case(
    "63 000 so‘mlik order va 1 dona bepul bonus", kind="Biznes testi",
    purpose="Har biri 7 000 so‘mdan 10 dona mahsulotga 10% aksiya chegirmasi va 1 dona bepul bonus qo‘shib order saqlash.",
    expected="Order jami 63 000 so‘m. Bonus 1 dona, narxi 0. Saqlangan miqdorlar tekshiriladi va ikkala mahsulotning ombordagi boshlang‘ich qoldig‘i qayd etiladi.",
)
@pytest.mark.order_requires('test_002_stock', 'test_00_prepare_client', 'test_01_prepare_promotions', 'test_01a_prepare_discount', 'test_03a_prepare_stock')
def test_04_create_promoted_order(workflow_order):
    run_create_promoted_order(workflow_order)

@order_report_case(
    "Order jo‘natilganda ombor va qarz", kind="Biznes testi",
    purpose="Orderni bevosita Черновик → Архив o‘tkazgandan keyin ombor qoldig‘i hamda klient qarzini tekshirish.",
    expected="Asosiy mahsulot 10 dona, bonus 1 dona kamayadi. Order qarzi 63 000 so‘m. Ombor rezervi boshlang‘ich miqdorga teng.",
)
@pytest.mark.order_requires('test_002_stock', 'test_04_create_promoted_order')
def test_05_ship_order(workflow_order):
    run_ship_order(workflow_order)

@order_report_case(
    "Qaytarishdan oldin orderni to‘liq to‘lash", kind="Biznes testi",
    purpose="Klientdan 63 000 so‘m kirim qilish va shu mablag‘ bilan aynan tekshirilayotgan order qarzini yopish.",
    expected="Order qarzi, ishlatilmagan avans va klient balansi 0. Order va to‘lov IDlari saqlanadi.",
)
@pytest.mark.order_requires('test_002_stock', 'test_05_ship_order')
def test_06_pay_order(workflow_order):
    run_pay_order(workflow_order)

@order_report_case(
    "2 dona mahsulot va bonusni qaytarish", kind="Biznes testi",
    purpose="To‘langan orderdan 2 dona mahsulot va 1 dona bepul bonusni qaytarish; qoralama va arxiv holatlaridagi natijalarni solishtirish.",
    expected="Qoralamada ombor va balans o‘zgarmaydi. Arxivlangach mahsulot 2 dona, bonus 1 dona omborga qaytadi. Klient avansi 12 600 so‘m, order qarzi 0.",
)
@pytest.mark.order_requires('test_002_stock', 'test_06_pay_order', 'test_02_prepare_return_price', 'test_03_prepare_reason')
def test_07_partial_return(workflow_order):
    run_partial_return(workflow_order)

@order_report_case(
    "Qolgan 8 dona mahsulotni qaytarish", kind="Biznes testi",
    purpose="Shu orderning qolgan 8 dona mahsulotini qaytarish. Oldin qaytarilgan bonus yana qaytarilmasligini tekshirish.",
    expected="Avans yana 50 400 so‘m oshib, jami 63 000 so‘m bo‘ladi. Ikkala mahsulotning ombor qoldig‘i boshlang‘ich miqdorga qaytadi. Order qarzi 0.",
)
@pytest.mark.order_requires('test_002_stock', 'test_07_partial_return')
def test_08_remaining_return(workflow_order):
    run_remaining_return(workflow_order)
