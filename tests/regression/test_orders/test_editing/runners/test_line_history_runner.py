"""SCN-024. KG qatorining o‘zgarishlar tarixi."""
import pytest

from tests.regression.test_orders.helpers.flows.fractional_quantity import (
    run_fractional_draft, run_rescale,
)
from tests.regression.test_orders.test_editing.business_cases.line_history import run_line_history
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    order_report_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)

GROUP = "line_history"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@order_report_case(
    "KG mahsulotini tayyorlash", kind="Tayyorlov",
    purpose="Guruh uchun alohida katalog va kg o‘lchov birligini tekshirish.",
    expected="Kilogrammli tovar o‘z kodi va IDsi bilan saqlangan.",
)
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP, kg_goods=True)


@order_report_case(
    "Guruh narxlarini tayyorlash", kind="Tayyorlov",
    purpose="KG mahsuloti va guruh uchun zarur narx turlarini tekshirish.",
    expected="KG narxi 1 000 so‘m, talab qilingan narxlar qayta o‘qilgan.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP, initial_price=1000)


@stock_setup_case
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP, goods_on_balance="N")


@order_report_case(
    "Alohida klientni tayyorlash", kind="Tayyorlov",
    purpose="Guruh klientini ish zonasiga biriktirish.",
    expected="Faol klient va xona bog‘lanishi tasdiqlangan.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose="line-history", kind="audit", directory=regression_case_dir,
    )


@order_report_case(
    "1,25 kg uchun chegirmali qoralamani saqlash", kind="Biznes testi",
    purpose="1,25 kg uchun chegirmali qoralamani saqlash",
    expected="1 250 − 125 = 1 125 so‘m.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_01_discount_at_125(workflow_order):
    run_fractional_draft(workflow_order)


@order_report_case(
    "Shu qoralamada miqdorni 2,5 kg ga oshirish", kind="Biznes testi",
    purpose="Shu qoralamada miqdorni 2,5 kg ga oshirish",
    expected="2 500 − 250 = 2 250 so‘m. Edit’da −100 so‘m/kg saqlangan.",
)
@pytest.mark.order_requires("test_01_discount_at_125")
def test_02_discount_at_250(workflow_order):
    run_rescale(workflow_order)


@order_report_case(
    "KG qatori tahririning tarixini tekshirish", kind="Biznes testi",
    purpose="Buyurtma tarixidan guruh mahsulotining yangilangan qatorini ochish.",
    expected="Miqdor 1,25 → 2,5 kg, chegirma −125 → −250, jami 1 125 → 2 250 so‘m.",
)
@pytest.mark.order_requires("test_02_discount_at_250")
def test_03_line_history(workflow_order):
    run_line_history(workflow_order)
