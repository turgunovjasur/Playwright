"""Yetkazilgan buyurtmaning bir qismi rad etilganda sotuv summasi va hisobi."""
import pytest

from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case, stock_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import (
    run_prepare_catalog, run_prepare_prices, run_prepare_stock,
)
from tests.regression.test_orders.setup_cases.quantity_discount import run_prepare_quantity_discount
from tests.regression.test_orders.test_returns.business_cases.partial_refusal import run_partial_refusal

GROUP = "partial_refusal"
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
    "Yetkazishda rad etish uchun alohida mijoz", kind="Tayyorlov",
    purpose="Mijozni yaratish va ish zonasiga bog‘lash.",
    expected="Mijoz IDsi va ish zonasiga a’zoligi tasdiqlangan.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose="partial-refusal", kind="delivery", directory=regression_case_dir,
    )


@order_report_case(
    "10 donaga 10 foiz chegirma", kind="Tayyorlov",
    purpose="Guruh mahsulotiga miqdor bo‘yicha aksiyani yaratish.",
    expected="10 dona chegarasi va 10 foiz chegirma saqlangan.",
)
@pytest.mark.order_requires("test_001_prices")
def test_01_prepare_discount(business_baseline, workflow_data, regression_case_dir):
    run_prepare_quantity_discount(
        business_baseline, workflow_data.setdefault("promotions", {}), regression_case_dir,
    )


@order_report_case(
    "N03 · Yetkazilgan 10 donadan 3 tasini rad etish", kind="Biznes testi",
    purpose="63 000 so‘mlik buyurtmada 3 donani rad etish va operator ko‘rgan summani qayta ochilgan karta bilan solishtirish.",
    expected="7 dona sotilgan. Aksiya chegarasidan past miqdor uchun karta, arxiv va shu IDning qarzi 49 000 so‘m.",
)
@pytest.mark.order_requires("test_002_stock", "test_00_prepare_client", "test_01_prepare_discount")
def test_02_partial_refusal(workflow_order):
    run_partial_refusal(workflow_order)
