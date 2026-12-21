"""Mahsulot fotosurati / Import · https://api.greenwhite.uz/#/references/product-photo-import"""
import allure

from tests.api.core.client import require_fields
from tests.api.core.public_client import accepted, check
from tests.api.methods.products import product_photo_import
from tests.api.business.receipts import prepare
from ..checks import marks
from ..media import upload_qa_photo


pytestmark = marks("Mahsulot fotosurati / Import")


@allure.title("Mahsulot fotosurati / Import · Mavjud bo‘lmagan mahsulotga surat biriktirilmaydi")
def test_product_photo_import(api, qa_code):
    """1. Mavjud bo‘lmagan mahsulotga surat biriktirilmaydi."""
    with allure.step("1 · Mavjud bo‘lmagan mahsulotga surat biriktirilmaydi"):
        payload = [{"code": qa_code, "photo": "0" * 64}]
        api.expect_rejection(product_photo_import, payload,
                             reason=r"product|продукт|товар|номенклатур|ТМЦ", reference=qa_code)


@allure.title("Mahsulot fotosurati / Import · Yuklangan rasm faqat yangi QA mahsulotiga birikadi")
def test_product_photo_import_save(api, smartup):
    """1. Yuklangan rasm faqat yangi QA mahsulotiga birikadi."""
    with allure.step("1 · Yuklangan rasm faqat yangi QA mahsulotiga birikadi"):
        _, _, setup = smartup
        _, _, goods, _ = prepare(smartup)
        digest = upload_qa_photo(setup)
        item = {"code": goods["code"], "photo": digest}
        accepted(product_photo_import(api, [item]), code=goods["code"])
        saved = setup.model("anor/mr/product/inventory_view", product_id=goods["id"])
        require_fields(saved, code=goods["code"])
        check("Biriktirilgan suratlar", len(saved["photos"]), 1)
        check("Fayl SHA qiymati", digest in str(saved["photos"][0]), True)
