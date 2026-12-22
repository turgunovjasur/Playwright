"""SCN-052. Mahsulot kartasi va ikki valyutadagi narx."""
import pytest

from tests.regression.test_orders.helpers.reporting import order_report_case
from tests.regression.test_orders.test_products.business_cases.product_catalog import (
    run_create_product, run_import_products,
)

GROUP = "product_catalog"
pytestmark = [pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP)]


@order_report_case(
    "Mahsulot kartasi va ikki valyutadagi narx", kind="Biznes testi",
    purpose="Yangi tovar yaratib, kartasi, birligi, vazni, hajmi va to‘plamini qayta o‘qish.",
    expected="Shu mahsulotda 5 000 UZS va 5 USD saqlangan.",
)
@pytest.mark.order_requires()
def test_01_create_product(catalog_order):
    """1. Mahsulot yaratish. 2. Kartasi va ikkala narxni tekshirish."""
    run_create_product(catalog_order)


@order_report_case(
    "Beshta mahsulotni shablondan import qilish", kind="Biznes testi",
    purpose="Administrator importidan so‘ng tovarlarni filial to‘plamiga ulash va narxlash.",
    expected="Beshta alohida ID, asl kod va o‘lchovlar hamda har biri uchun ikkala narx mos.",
)
@pytest.mark.order_requires()
def test_02_import_products(catalog_order, page, regression_case_dir):
    """1. Shablonni yuklash. 2. Beshta kartani tekshirish. 3. Narxlarni qayta o‘qish."""
    run_import_products(catalog_order, page, regression_case_dir)
