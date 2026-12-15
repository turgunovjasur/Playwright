"""SCN-039. Sotuv omborini to‘ldirish va 5 donani shu ombordan sotish."""
import pytest

from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)

from tests.regression.test_orders.test_stock.setup_cases.two_warehouses import (
    run_prepare_two_warehouse_client, run_prepare_two_warehouses,
    run_prepare_two_warehouse_stock,
)
from tests.regression.test_orders.test_stock.business_cases.transfer_sale import transfer_three, sell_from_destination

from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)

pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group("stock_transfer")]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    """Exact lookup → missing catalog create → saved ID/name verification."""
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, "stock_transfer")


@price_setup_case
@pytest.mark.order_requires('test_000_catalog')
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    """Read saved prices → set missing own price → verify 7000."""
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, "stock_transfer")


@stock_setup_case
@pytest.mark.order_requires('test_001_prices')
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    """Own posted documents → live UI physical/reserved/free stock."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, "stock_transfer")


@order_report_case(
    "Ikki omborli order uchun alohida klient · OW-00", kind="Tayyorlov",
    purpose="Ikki ombor testiga tegishli klient yaratish va ish zonasiga biriktirish.",
    expected="Saved klient IDsi va xona bog‘lanishi mos; boshqa klient va bog‘lanishlar saqlangan.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    run_prepare_two_warehouse_client(business_baseline, workflow_data, regression_case_dir)


@order_report_case(
    "Alohida ikkinchi omborni yaratish · OW-01", kind="Tayyorlov",
    purpose="UI orqali yangi Minor ombor yaratib test ish zonasiga bog‘lash.",
    expected="Yangi faol ombor IDsi qayta o‘qilgan; xonada oldingi omborlar va aynan yangi ombor mavjud.",
)
@pytest.mark.order_requires('test_00_prepare_client')
def test_01_prepare_warehouses(workflow_order, regression_case_dir):
    run_prepare_two_warehouses(workflow_order, regression_case_dir)


@order_report_case(
    "Omborlarda 10 va 2 dona", kind="Tayyorlov",
    purpose="Sotuv omborini tayyorlash.",
    expected="A da 10, B da 2 dona.",
)
@pytest.mark.order_requires('test_002_stock', 'test_01_prepare_warehouses')
def test_02_prepare_stock(workflow_order, regression_case_dir):
    run_prepare_two_warehouse_stock(workflow_order, regression_case_dir, minimums=(10, 2))


@order_report_case(
    "3 donani jo‘natish va qabul qilish", kind="Biznes testi",
    purpose="A dan B ga ichki ko‘chirish.",
    expected="A da 7, B da 5 dona.",
)
@pytest.mark.order_requires("test_02_prepare_stock")
def test_03_transfer(workflow_order):
    transfer_three(workflow_order)


@order_report_case(
    "B ombordan sotuv", kind="Biznes testi",
    purpose="B ombordan 5 dona sotish.",
    expected="A da 7, B da 0 dona.",
)
@pytest.mark.order_requires("test_03_transfer")
def test_04_sell(workflow_order):
    sell_from_destination(workflow_order)
