"""SCN-030 · Xarid bilan birga va qisman ombor kirimi."""
import pytest

from tests.regression.test_orders.helpers.reporting import order_report_case
from tests.regression.test_orders.setup_cases.catalog_stock import run_prepare_catalog
from tests.regression.test_purchases.test_receipts.business_cases.receipts import automatic_receipt, partial_receipts
from tests.regression.test_purchases.groups import GROUP
from tests.regression.test_purchases.setup_cases.supplier import run_prepare_supplier

FLOWS = ("automatic_receipt", "partial_receipts")
pytestmark = [
    pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP),
]


@order_report_case(
    "Ikki alohida mahsulot", kind="Tayyorlov",
    purpose="Har bir kirim uchun alohida SKU tayyorlash.",
    expected="Ikkita noyob SKU saqlangan.",
)
@pytest.mark.order_requires()
def test_000_catalog(business_baseline, catalog_data, regression_case_dir):
    for flow in FLOWS:
        run_prepare_catalog(business_baseline, catalog_data.setdefault(flow, {}), regression_case_dir, flow)


@order_report_case(
    "Yetkazib beruvchilar", kind="Tayyorlov",
    purpose="Har bir SKU uchun alohida yetkazib beruvchi tayyorlash.",
    expected="Har biri o‘z mahsulotiga biriktirilgan.",
)
@pytest.mark.order_requires("test_000_catalog")
def test_01_prepare_suppliers(purchase_case):
    for flow in FLOWS:
        with purchase_case(flow) as case:
            run_prepare_supplier(case)


@order_report_case(
    "Xarid bilan avtomatik kirim", kind="Biznes testi",
    purpose="Omborni tanlab xaridni o‘tkazish.",
    expected="Bitta kirim, 10 dona va 50 000 so‘m.",
)
@pytest.mark.order_requires("test_01_prepare_suppliers")
def test_02_automatic_receipt(purchase_case):
    with purchase_case("automatic_receipt") as case:
        automatic_receipt(case)


@order_report_case(
    "Bitta xaridni 6 va 4 dona qilib qabul qilish", kind="Biznes testi",
    purpose="Bir manbadan ikkita kirimni o‘tkazish.",
    expected="Ikki kirim 6 / 30 000 va 4 / 20 000. Ombor hisobotida jami 10, band 0, erkin 10.",
)
@pytest.mark.order_requires("test_01_prepare_suppliers")
def test_03_partial_receipts(purchase_case):
    with purchase_case("partial_receipts") as case:
        partial_receipts(case)
