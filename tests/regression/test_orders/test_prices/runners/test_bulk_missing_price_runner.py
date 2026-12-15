"""Narxi yo‘q mahsulotda eski narx turini saqlash."""
import pytest

from tests.regression.test_orders.test_prices.business_cases.bulk_missing_price import run_change_price_types
from tests.regression.test_orders.helpers.flows.mixed_units import run_mixed_draft
from tests.regression.test_orders.setup_cases.mixed_unit_prices import run_mixed_prices
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    order_report_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_stock,
)

GROUP = "bulk_missing_price"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@order_report_case(
    "KG va dona mahsulotlarini tayyorlash", kind="Tayyorlov",
    purpose="Ikkita alohida tovarning IDsi va o‘lchov birligini tekshirish.",
    expected="Birinchi mahsulot kg, ikkinchisi dona.",
)
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP, kg_goods=True)


@order_report_case(
    "KG va dona uchun narx turlarini tayyorlash", kind="Tayyorlov",
    purpose="KG narxini 1 000 so‘m qilib belgilash, dona mahsulotning narx turi va xona bog‘lanishini tekshirish.",
    expected="Dona mahsulotning eski va yangi narxi 1 500 so‘m, KG uchun yangi narx bo‘sh.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    run_mixed_prices(business_baseline, catalog_data, regression_case_dir, GROUP, change_price=True)


@stock_setup_case
@pytest.mark.order_requires("test_001_prices")
def test_002_stock(catalog_order, catalog_data, regression_case_dir):
    run_prepare_stock(catalog_order, catalog_data, regression_case_dir, GROUP, goods_on_balance="N", second_sale_product=True)


@order_report_case(
    "Alohida klientni tayyorlash", kind="Tayyorlov",
    purpose="Guruh klientini ish zonasiga biriktirish.",
    expected="Faol klient va xona bog‘lanishi tasdiqlangan.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose="bulk_missing_price", kind="bulk", directory=regression_case_dir,
    )


@order_report_case(
    "KG va dona qatorli qoralamani saqlash", kind="Biznes testi",
    purpose="KG va dona qatorli qoralamani saqlash",
    expected="2 250 + 1 500 = 3 750 so‘m, ikkita eski narx turi.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client")
def test_01_mixed_draft(workflow_order, catalog_data):
    run_mixed_draft(workflow_order, catalog_data)


@order_report_case(
    "Ikki eski narx turini yangi turga almashtirish", kind="Biznes testi",
    purpose="Ikki eski narx turini yangi turga almashtirish",
    expected="KG eski turda, dona yangi turda. Saqlangan jami 3 750 so‘m.",
)
@pytest.mark.order_requires("test_01_mixed_draft")
def test_02_change_price_types(workflow_order, catalog_data):
    run_change_price_types(workflow_order, catalog_data)
