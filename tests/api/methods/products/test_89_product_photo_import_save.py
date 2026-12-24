"""Mahsulot fotosurati / Import"""
import allure
import pytest

from tests.shared.inventory_routes import read_product
from tests.api.core.client import require_fields
from tests.api.core.endpoints.products import product_photo_import
from tests.api.core.public_client import accepted, check
from tests.api.core.reporting import method_case
from tests.api.helpers.media import upload_qa_photo
from tests.api.helpers.receipts import prepare


pytestmark = pytest.mark.api_external


def run_product_photo_import_save(api, smartup):
    """1. Yuklangan rasm faqat yangi QA mahsulotiga birikadi."""
    with allure.step("1 · Yuklangan rasm faqat yangi QA mahsulotiga birikadi"):
        _, _, setup = smartup
        _, _, goods, _ = prepare(smartup)
        digest = upload_qa_photo(setup)
        item = {"code": goods["code"], "photo": digest}
        accepted(product_photo_import(api, [item]), code=goods["code"])
        saved = read_product(setup, goods["id"])
        require_fields(saved, code=goods["code"])
        check("Biriktirilgan suratlar", len(saved["photos"]), 1)
        check("Fayl SHA qiymati", digest in str(saved["photos"][0]), True)


case = method_case(
    run_product_photo_import_save, "Mahsulot fotosurati / Import",
    "POS-01 · Yuklangan rasm faqat yangi QA mahsulotiga birikadi",
    "https://api.greenwhite.uz/#/references/product-photo-import",
)


@case
def test_89_product_photo_import_save(api, smartup):
    run_product_photo_import_save(api, smartup)
