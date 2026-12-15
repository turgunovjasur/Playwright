"""SCN-041. Tashkilotlararo jo‘natish va qabul."""
import pytest

from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import run_prepare_catalog, run_prepare_prices, run_prepare_stock
from tests.regression.test_orders.test_stock.business_cases.interorg_transfer import prepare_recipient, receive_four, send_four

GROUP = "interorg_transfer"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "Qabul qiluvchi ombor va operator", kind="Tayyorlov",
    purpose="Test filialida qabul formasini ochish.",
    expected="Yangi mahsulotning qoldig‘i 0.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_01_receiver(catalog_order, workflow_data, session_browser, regression_case_dir):
    prepare_recipient(catalog_order, workflow_data, session_browser, regression_case_dir)


@order_report_case(
    "Jo‘natish narxi", kind="Tayyorlov",
    purpose="Mahsulot qiymatini tekshirish.",
    expected="Har dona 7 000 so‘m.",
)
@pytest.mark.order_requires("test_01_receiver")
def test_02_prices(business_baseline, catalog_data, regression_case_dir):
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP)


@stock_setup_case
@pytest.mark.order_requires("test_02_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "4 donani boshqa tashkilotga yuborish", kind="Biznes testi",
    purpose="Jo‘natish hisobotini hujjat bilan solishtirish.",
    expected="Yuboruvchi omborda 6 dona, yo‘lda 4 dona.",
)
@pytest.mark.order_requires("test_002_stock")
def test_03_send(catalog_order, workflow_data):
    send_four(catalog_order, workflow_data)


@order_report_case(
    "4 donani qabul qiluvchi omborga kiritish", kind="Biznes testi",
    purpose="Oldingi jo‘natmani omborga qabul qilish.",
    expected="Yuboruvchida 6, qabul qiluvchida 4, yo‘lda 0 dona.",
)
@pytest.mark.order_requires("test_03_send")
def test_04_receive(catalog_order, workflow_data, session_browser):
    receive_four(catalog_order, workflow_data, session_browser)
