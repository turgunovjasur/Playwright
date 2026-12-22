"""SCN-053. Nusxa va asl qoralama mustaqilligi."""
import pytest

from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)
from tests.regression.test_orders.test_editing.business_cases.draft_actions import (
    run_copy_discard, run_edit_metadata, run_order_validation,
)

GROUP = "draft_actions"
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
    "Nusxa va asl qoralama mustaqilligi", kind="Biznes testi",
    purpose="Nusxani o‘zgartirish va asl buyurtma tahriridan saqlamasdan chiqish.",
    expected="Ikki xil ID, asl summa 100 USD, nusxa 200 USD.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_01_copy_discard(workflow_order):
    """1. Nusxa olish. 2. Nusxani saqlash. 3. Asl tahrirni tashlab ikkala summani tekshirish."""
    run_copy_discard(workflow_order)


@order_report_case(
    "Miqdor, TTN va izohni birga tahrirlash", kind="Biznes testi",
    purpose="Ikki donalik qoralamani uch donaga o‘zgartirish.",
    expected="Shu IDda yangi TTN, yangi izoh va 300 USD.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_02_edit_metadata(workflow_order):
    """1. Qoralama yaratish. 2. Miqdor, TTN va izohni tahrirlash. 3. Shu IDni qayta ochish."""
    run_edit_metadata(workflow_order)


@order_report_case(
    "Bo‘sh buyurtma, nol miqdor va to‘lov turi", kind="Biznes testi",
    purpose="Bo‘sh, nol miqdorli va to‘lov turisiz buyurtma cheklovlarini tekshirish.",
    expected="To‘lov turisiz «Новый» va «В обработке» mumkin. Keyingi to‘rt statusda A02-16-047 chiqadi.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_03_order_validation(workflow_order):
    """1. Bo‘sh va nol qatorni tekshirish. 2. To‘lov turisiz tasdiqlashni sinash."""
    run_order_validation(workflow_order)
