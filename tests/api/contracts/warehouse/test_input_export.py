"""Kirim / Eksport · https://api.greenwhite.uz/#/documents-warehouse/receipts-to-warehouse-export"""
import allure

from tests.api.core.public_client import one
from tests.api.methods.warehouse import input_export
from tests.api.business.receipts import receive, verify_receipt
from ..checks import marks


pytestmark = marks("Kirim / Eksport")


@allure.title("Kirim / Eksport · Kirim bilan xarid qatorini bog‘lash")
def test_input_export(api, qa_purchase):
    """1. Kirim bilan xarid qatorini bog‘lash."""
    with allure.step("1 · Kirim bilan xarid qatorini bog‘lash"):
        prepared, source = qa_purchase
        ref, _, goods, warehouse = prepared
        number = ref + "R"
        identity = receive(api, warehouse, goods, source, number, 4)
        doc = one(input_export(api, {"external_id": number}), "input", input_id=identity)
        verify_receipt(doc, warehouse, goods, source, 4)
