"""SCN-026. Tovar va xizmatga umumiy 17% chegirma."""
import pytest

from tests.regression.test_orders.test_discounts.business_cases.goods_service_discount import run_mixed_discount, run_reopen_mixed_discount
from tests.regression.test_orders.setup_cases.order_services import run_prepare_services
from tests.regression.test_orders.setup_cases.margin import run_prepare_margin
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)

GROUP = "goods_service_discount"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "Tovar narxini belgilash", kind="Tayyorlov",
    purpose="Alohida mahsulot narxini saqlash.",
    expected="Bir dona 1 500 so‘m.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP, initial_price=1500)


@stock_setup_case
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "Aralash buyurtma klienti", kind="Tayyorlov",
    purpose="Klientni ish zonasiga biriktirish.",
    expected="Klient ID va nomi mos.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose="mixed-service", kind="discount", directory=regression_case_dir,
    )


@order_report_case(
    "Xizmatni tayyorlash", kind="Tayyorlov",
    purpose="Alohida faol xizmat yaratish.",
    expected="Narxi 1 200 so‘m.",
)
@pytest.mark.order_requires()
def test_00_services(business_baseline, workflow_data, regression_case_dir):
    run_prepare_services(business_baseline, workflow_data, regression_case_dir, count=1)


@order_report_case(
    "17% chegirmani tayyorlash", kind="Tayyorlov",
    purpose="Chegirmani filial va ish zonasiga biriktirish.",
    expected="Faol −17% tanlash mumkin.",
)
@pytest.mark.order_requires()
def test_00_margin(order_page, business_baseline, workflow_data, regression_case_dir):
    run_prepare_margin(order_page, business_baseline, workflow_data, regression_case_dir, percent="17")


@order_report_case(
    "Tovar va xizmatga 17% chegirma", kind="Biznes testi",
    purpose="3 000 so‘mlik tovar va 1 200 so‘mlik xizmatni saqlash.",
    expected="Jami 3 486 so‘m.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client", "test_00_services", "test_00_margin")
def test_01_mixed_discount(workflow_order):
    run_mixed_discount(workflow_order)


@order_report_case(
    "Qoralamadagi tarkib va summani qayta tekshirish", kind="Biznes testi",
    purpose="Ayni buyurtmaning View va Edit formasini ochish.",
    expected="Chegirma 714, foiz 17%, jami 3 486 so‘m.",
)
@pytest.mark.order_requires("test_01_mixed_discount")
def test_02_reopen(workflow_order):
    run_reopen_mixed_discount(workflow_order)
