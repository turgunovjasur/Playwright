"""Mahsulot fotosurati / Import"""
import allure
import pytest

from tests.api.core.endpoints.products import product_photo_import
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_product_photo_import(api, qa_code):
    """1. Mavjud bo‘lmagan mahsulotga surat biriktirilmaydi."""
    with allure.step("1 · Mavjud bo‘lmagan mahsulotga surat biriktirilmaydi"):
        payload = [{"code": qa_code, "photo": "0" * 64}]
        api.expect_rejection(product_photo_import, payload,
                             reason=r"product|продукт|товар|номенклатур|ТМЦ", reference=qa_code)


case = method_case(
    run_product_photo_import, "Mahsulot fotosurati / Import",
    "NEG-01 · Mavjud bo‘lmagan mahsulotga surat biriktirilmaydi",
    "https://api.greenwhite.uz/#/references/product-photo-import",
)


@case
def test_88_product_photo_import(api, qa_code):
    run_product_photo_import(api, qa_code)
