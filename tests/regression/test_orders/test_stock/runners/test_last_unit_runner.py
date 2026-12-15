import pytest

from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)
from tests.regression.test_orders.test_stock.business_cases.last_unit import run_last_unit

GROUP = "last_unit"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    """1. Guruhga alohida tovar yaratish. 2. Saqlangan IDni tekshirish."""
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP)


@price_setup_case
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    """1. Narxni belgilash. 2. Saqlangan 7 000 so‘mni tekshirish."""
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP)


@stock_setup_case
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    """1. Kirim qilish. 2. 1 dona erkin qoldiqni tekshirish."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "Oxirgi dona uchun ikkita turli mijoz", kind="Tayyorlov",
    purpose="Ikki alohida mijozni yaratish va ish zonasiga biriktirish.",
    expected="Mijozlarning IDlari turlicha, ikkalasi ham ish zonasida faol.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    """1. Mijozni yaratish. 2. Ish zonasiga bog‘langanini tekshirish."""
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose=GROUP, kind="primary", directory=regression_case_dir,
    )
    workflow_data["competitor"] = prepare_order_client(
        business_baseline, purpose=GROUP, kind="second", directory=regression_case_dir,
    )
    if workflow_data["client"]["person_id"] == workflow_data["competitor"]["person_id"]:
        raise AssertionError("Ikki alohida mijoz kerak")


@order_report_case(
    "Oxirgi donani ikki oynadan bir vaqtda band qilish", kind="Biznes testi",
    purpose="Bitta adminning ikki oynasida turli mijozlarga bir xil partiyaning oxirgi donasini saqlash.",
    expected="Bitta yangi buyurtma va bitta rad javobi. Omborda 1 dona, band 1, erkin 0.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_01_last_unit(workflow_order):
    """1. Ikki savat. 2. Bir vaqtda ikkita saqlash. 3. Buyurtmalar va rezerv."""
    run_last_unit(workflow_order)
