"""SCN-056. 4-sonli yukxatni buyurtmaga solishtirish."""
import pytest

from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)
from tests.regression.test_orders.test_export.business_cases.invoice_four import (
    run_invoice_four,
)

GROUP = "invoice_four"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    """1. Alohida tovar yaratish. 2. Kodi va IDsi bilan qayta o‘qish."""
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "100 USD sotuv narxini belgilash", kind="Tayyorlov",
    purpose="Guruh tovariga AQSH dollari narx turini qo‘llash.",
    expected="Katalogda aynan shu narx turida 100 USD.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    """1. Narx belgilash. 2. Katalogdan tekshirish."""
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP, initial_price=100, usd=True)


@stock_setup_case
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    """1. Kirimni o‘tkazish. 2. Ombordagi mavjud va erkin qoldiqni solishtirish."""
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "Guruh uchun alohida mijoz", kind="Tayyorlov",
    purpose="Mijozni yaratish va savdo zonasiga ulash.",
    expected="Yagona faol mijoz shu zonada mavjud.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    """1. Mijozni tayyorlash. 2. Ish zonasini tekshirish."""
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose=GROUP, kind="sale", directory=regression_case_dir,
    )


@order_report_case(
    "4-sonli yukxatni buyurtmaga solishtirish", kind="Biznes testi",
    purpose="Buyurtmaning o‘z HTML yukxatini ochish va qatorini tekshirish.",
    expected="TTN, mahsulot, miqdor va jami 200 USD mos. Mijoz, valyuta, kod va narx shablon sozlamasiga mos.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_01_invoice_four(workflow_order, catalog_data):
    """1. Buyurtmani ochish. 2. Yukxatdagi mahsulot va summani solishtirish."""
    run_invoice_four(workflow_order, catalog_data["goods"]["code"])
