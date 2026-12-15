"""Kirimda order qarzini avtomatik yopish."""
import pytest

from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)

from tests.regression.test_orders.test_payments.business_cases.cashin_auto_offset import (
    run_archive_order,
    run_post_auto_offset,
)
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)

GROUP = "auto_offset"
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
        business_baseline, purpose="payment", kind="auto-offset", directory=regression_case_dir,
    )


@order_report_case(
    "14 000 so‘mlik order yaratish va arxivlash", kind="Biznes testi",
    purpose="2 dona TMZli buyurtmani saqlash va arxivga o‘tkazish.",
    expected="Aynan shu order IDsi uchun 14 000 qarz, avans 0.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_01_archive_order(workflow_order):
    run_archive_order(workflow_order)


@order_report_case(
    "Kirim orqali order qarzini avtomatik yopish", kind="Biznes testi",
    purpose="Avtomatik hisob-kitobni yoqib, 14 000 so‘m kirimni o‘tkazish.",
    expected="Kirim IDsi va posted holati tasdiqlanadi. Tarixda bitta 14 000 so‘mlik yozuv shu orderga tegishli, avans va balans 0.",
)
@pytest.mark.order_requires("test_01_archive_order")
def test_02_post_auto_offset(workflow_order):
    run_post_auto_offset(workflow_order)
