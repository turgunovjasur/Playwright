"""Orderdan oldin olingan avans."""
import pytest

from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)

from tests.regression.test_orders.test_payments.business_cases.prepayment_first import (
    run_post_advance,
    run_archive_after_advance,
    run_apply_advance,
)
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)

GROUP = "prepayment_first"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP)


@price_setup_case
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP)


@stock_setup_case
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "Alohida klient yaratish", kind="Tayyorlov",
    purpose="Guruh uchun yangi klient yaratish va xonaga biriktirish.",
    expected="Klient IDsi va xona bog‘lanishi tekshirilgan.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose="payment", kind="prepayment-first", directory=regression_case_dir,
    )


@order_report_case(
    "Orderdan oldin 20 000 so‘m avans olish", kind="Biznes testi",
    purpose="Toza klient uchun avtomatik hisob-kitobsiz kirim o‘tkazish.",
    expected="Kirim IDsi, avans 20 000, qarz va ochiq order summasi 0.",
)
@pytest.mark.order_requires('test_00_prepare_client')
def test_01_post_advance(workflow_order):
    run_post_advance(workflow_order)


@order_report_case(
    "Avansdan keyin 14 000 so‘mlik order yaratish va arxivlash", kind="Biznes testi",
    purpose="Klientning oldingi avansini tekshirib, 2 dona TMZli order yaratish va arxivlash.",
    expected="Aynan shu order bo‘yicha qarz 14 000 va mavjud avans 20 000.",
)
@pytest.mark.order_requires('test_002_stock', 'test_01_post_advance')
def test_02_archive_after_advance(workflow_order):
    run_archive_after_advance(workflow_order)


@order_report_case(
    "Avansdan order qarzini yopish", kind="Biznes testi",
    purpose="Avansdan aniq order IDsi uchun 14 000 so‘m ajratish.",
    expected="Tarixda aynan shu orderga 14 000 ajratilgan. Qarz 0, avans va balans 6 000.",
)
@pytest.mark.order_requires("test_02_archive_after_advance")
def test_03_apply_advance(workflow_order):
    run_apply_advance(workflow_order)
