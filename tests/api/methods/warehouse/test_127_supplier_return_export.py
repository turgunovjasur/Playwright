"""Yetkazib beruvchiga qaytarish / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import supplier_return_export
from tests.api.core.public_client import one
from tests.api.core.reporting import method_case
from tests.api.helpers.supplier_returns import save_return


pytestmark = pytest.mark.api_external


def run_supplier_return_export(api, qa_supplier_return):
    """1. Yetkazib beruvchi va xaridga bog‘langan qaytarim."""
    with allure.step("1 · Yetkazib beruvchi va xaridga bog‘langan qaytarim"):
        prepared, data = qa_supplier_return
        identity = save_return(api, prepared, data)
        one(supplier_return_export(api, {"external_id": data["external_id"]}), "return", return_id=identity,
            supplier_code=prepared[1], purchase_id=data["purchase_id"], status="D")


case = method_case(
    run_supplier_return_export, "Yetkazib beruvchiga qaytarish / Eksport",
    "POS-01 · Yetkazib beruvchi va xaridga bog‘langan qaytarim",
    "https://api.greenwhite.uz/#/documents-warehouse/return-to-suppliers-export",
)


@case
def test_127_supplier_return_export(api, qa_supplier_return):
    run_supplier_return_export(api, qa_supplier_return)
