"""SCN-058. To‘liq qaytarishni ikki marta arxivlash va tiklash."""
import pytest

from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)
from tests.regression.test_orders.setup_cases.return_price import run_prepare_return_price
from tests.regression.test_orders.setup_cases.return_reason import run_prepare_reason
from tests.regression.test_orders.test_returns.business_cases.return_reversal import (
    run_return_reversal,
)

GROUP = "return_reversal"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    """1. Alohida tovar yaratish. 2. Kodi va IDsi bilan qayta o‘qish."""
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP)


@price_setup_case
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    """1. Narx belgilash. 2. Katalogdan tekshirish."""
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP)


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
    "Возврат narx turini biriktirish", kind="Tayyorlov",
    purpose="Qaytarish formasiga kerakli tizim narx turini filial va ish zonasiga ulash.",
    expected="Aynan Возврат narx turi filial va ish zonasiga biriktirilgan. Oldingi narx turlari va bog‘lanishlar saqlanadi.",
)
@pytest.mark.order_requires()
def test_00_prepare_return_price(business_baseline, workflow_data, regression_case_dir):
    """1. Narx turini ulash. 2. Filial va zonada tekshirish."""
    run_prepare_return_price(business_baseline, workflow_data, regression_case_dir)


@order_report_case(
    "Qaytarish sababini tayyorlash", kind="Tayyorlov",
    purpose="Test uchun alohida faol qaytarish sababini yaratish.",
    expected="Saqlangan sabab ro‘yxatdan aynan nomi va kodi bilan topiladi.",
)
@pytest.mark.order_requires("test_00_prepare_client")
def test_00_prepare_reason(workflow_order):
    """1. Sababni yaratish. 2. Kodini tekshirish."""
    run_prepare_reason(workflow_order)


@order_report_case(
    "To‘liq qaytarishni ikki marta arxivlash va tiklash", kind="Biznes testi",
    purpose="Jo‘natilgan, arxivlangan va qoralama holatlarida aynan bitta hujjatni kuzatish.",
    expected="Qayta arxivlash mahsulot yoki avansni ikki marta oshirmaydi. Qoralamada dastlabki qarz va qoldiq tiklanadi.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client", "test_00_prepare_return_price", "test_00_prepare_reason")
def test_01_return_reversal(workflow_order):
    """1. To‘liq qaytarish. 2. Ikki arxivlash siklida ombor va balansni solishtirish."""
    run_return_reversal(workflow_order)
