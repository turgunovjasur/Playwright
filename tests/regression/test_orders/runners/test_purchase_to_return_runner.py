"""SCN-029. Bitta mahsulotning xaridi, ombor qabuli, sotuvi, to‘lovi va qaytarilishi."""

import pytest

from tests.regression.test_orders.business_cases.purchase_to_return import run_purchase_to_return
from tests.regression.test_orders.setup_cases.return_reason import run_prepare_reason
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client
from tests.regression.test_orders.helpers.reporting import (
    catalog_setup_case, order_report_case, price_setup_case,
)
from tests.regression.test_orders.setup_cases.catalog_stock import run_prepare_catalog, run_prepare_prices
from tests.regression.test_purchases.setup_cases.supplier import run_prepare_supplier
from tests.regression.test_orders.setup_cases.return_price import run_prepare_return_price

GROUP = "purchase_to_return"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@catalog_setup_case
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    run_prepare_catalog(business_baseline, catalog_data, regression_case_dir, GROUP)


@price_setup_case
@pytest.mark.order_requires("test_000_catalog")
def test_001_prices(business_baseline, catalog_data, regression_case_dir):
    run_prepare_prices(business_baseline, catalog_data, regression_case_dir, GROUP, initial_price=7000)


@order_report_case(
    "Alohida savdo mijozini tayyorlash", kind="Tayyorlov",
    purpose="Filial uchun yangi mijoz yaratish va ish zonasiga ulash.",
    expected="Mijoz o‘z IDsi bilan ish zonasiga biriktirilgan.",
)
@pytest.mark.order_requires()
def test_00_prepare_client(business_baseline, workflow_data, regression_case_dir):
    workflow_data["client"] = prepare_order_client(
        business_baseline, purpose="purchase", kind="sale", directory=regression_case_dir,
    )


@order_report_case(
    "Yetkazib beruvchiga xarid mahsulotini ulash", kind="Tayyorlov",
    purpose="Yetkazib beruvchini saqlash va guruh mahsulotini biriktirish.",
    expected="ТМЦ biriktirilgan ro‘yxatda ko‘rinadi.",
)
@pytest.mark.order_requires("test_000_catalog", "test_00_prepare_client")
def test_01_prepare_supplier(workflow_order):
    run_prepare_supplier(workflow_order)


@order_report_case(
    "Возврат narx turini biriktirish", kind="Tayyorlov",
    purpose="Qaytarish formasiga kerakli tizim narx turini filial va ish zonasiga ulash.",
    expected="Aynan Возврат narx turi filial va ish zonasiga biriktirilgan. Oldingi narx turlari va bog‘lanishlar saqlanadi.",
)
@pytest.mark.order_requires()
def test_02_prepare_return_price(business_baseline, workflow_data, regression_case_dir):
    run_prepare_return_price(business_baseline, workflow_data, regression_case_dir)


@order_report_case(
    "Qaytarish sababini tayyorlash", kind="Tayyorlov",
    purpose="Test uchun alohida faol qaytarish sababini yaratish.",
    expected="Saqlangan sabab ro‘yxatdan aynan nomi va kodi bilan topiladi.",
)
@pytest.mark.order_requires("test_00_prepare_client")
def test_03_prepare_reason(workflow_order):
    run_prepare_reason(workflow_order)


@order_report_case(
    "Xarid → ombor kirimi → sotuv → to‘lov → qaytarish", kind="Biznes testi",
    purpose="Guruh mahsuloti va mijozining ombor hamda hisob-kitob natijasini har hujjatdan keyin solishtirish.",
    expected="Xariddan keyin 0, kirimdan keyin 10, sotuv va to‘lovdan keyin 6, qaytarishdan keyin 7 dona. 28 000 so‘m qarz to‘lov bilan yopiladi. Qaytarilganda mijoz avansi 7 000 so‘m.",
)
@pytest.mark.order_requires("test_001_prices", "test_01_prepare_supplier", "test_02_prepare_return_price", "test_03_prepare_reason")
def test_04_purchase_to_return(workflow_order):
    run_purchase_to_return(workflow_order)
