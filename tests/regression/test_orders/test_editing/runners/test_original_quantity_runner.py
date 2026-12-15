"""SCN-042. Eski Заказы’da miqdorni tahrirlash va saqlangan summalarni tekshirish."""
import pytest

from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)
from tests.regression.test_orders.test_editing.business_cases.original_quantity import run_original_quantity
from tests.regression.test_orders.test_editing.business_cases.ordinary_goods_vat import run_ordinary_goods_vat
from tests.regression.helpers.runtime import order_page_context

GROUP = "original_quantity"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP)


@order_report_case(
    "Sotuv narxini 1 500 so‘m qilish", kind="Tayyorlov",
    purpose="Shu guruh mahsulotining narxini belgilash.",
    expected="Saqlangan bir dona narxi 1 500 so‘m.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP, initial_price=1500)


@stock_setup_case
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP, goods_on_balance="N")


@order_report_case(
    "Tahrirlash uchun alohida mijoz", kind="Tayyorlov",
    purpose="Mijozni yaratish va ish zonasiga biriktirish.",
    expected="Faol mijoz shu zonada mavjud.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose="original-quantity", kind="edit", directory=regression_case_dir,
    )


@order_report_case(
    "MIG-05 · Buyurtmaning dastlabki va joriy miqdori", kind="Biznes testi",
    purpose="Oddiy Заказы orqali 5 dona saqlash, shu buyurtmani 6 donaga tahrirlab uning kartasi va tahririni yana ochish.",
    expected="Buyurtma IDsi o‘sha. Dastlabki miqdor 5, joriy miqdor 6 va yakuniy summa 9 000 so‘m.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_01_original_quantity(workflow_order):
    run_original_quantity(workflow_order)


@order_report_case(
    "Oddiy tovar · 1 donadan 2 donaga o‘zgarganda QQS", kind="Biznes testi",
    purpose="Admin eski Заказы’da bitta oddiy tovarli qoralamani ochadi. 1 donani 2 donaga o‘zgartirib saqlaydi va o‘sha kartani qayta ochadi.",
    expected="1 donada jami 1 120 so‘m, QQS 120 so‘m. 2 donada jami 2 240 so‘m, shundan QQS 240 so‘m.",
)
@pytest.mark.order_requires()
def test_02_ordinary_goods_vat(session_browser, api_business_baseline, regression_case_dir, request):
    with order_page_context(session_browser, request.node) as admin_page:
        run_ordinary_goods_vat(admin_page, api_business_baseline, regression_case_dir)
