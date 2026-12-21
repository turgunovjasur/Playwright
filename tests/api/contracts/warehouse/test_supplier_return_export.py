"""Yetkazib beruvchiga qaytarish / Eksport · https://api.greenwhite.uz/#/documents-warehouse/return-to-suppliers-export"""
import allure

from tests.api.core.public_client import one
from tests.api.methods.warehouse import supplier_return_export
from tests.api.business.supplier_returns import save_return
from ..checks import marks


pytestmark = marks("Yetkazib beruvchiga qaytarish / Eksport")


@allure.title("Yetkazib beruvchiga qaytarish / Eksport · Yetkazib beruvchi va xaridga bog‘langan qaytarim")
def test_supplier_return_export(api, qa_supplier_return):
    """1. Yetkazib beruvchi va xaridga bog‘langan qaytarim."""
    with allure.step("1 · Yetkazib beruvchi va xaridga bog‘langan qaytarim"):
        prepared, data = qa_supplier_return
        identity = save_return(api, prepared, data)
        one(supplier_return_export(api, {"external_id": data["external_id"]}), "return", return_id=identity,
            supplier_code=prepared[1], purchase_id=data["purchase_id"], status="D")
