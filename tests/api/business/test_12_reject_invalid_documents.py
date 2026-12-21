"""API-12 · Noto‘g‘ri xarid va kirim statuslari qoldiqni o‘zgartirmaydi"""
import allure
import pytest

from tests.api.core.endpoints import warehouse as wh
from tests.api.core.public_client import check, exported
from tests.api.core.reporting import business_case
from tests.api.helpers.invalid_documents import check_absent
from tests.api.helpers.inventory import stock
from tests.api.helpers.receipts import prepare, purchase, purchase_data, receipt_data, receive


pytestmark = pytest.mark.api_external


def run_invalid_documents(smartup):
    """1. Qisman kirim. 2. Noma’lum xarid statusi. 3. X holatidagi kirim. 4. Hujjat va qoldiq."""
    _, external, setup = smartup
    with allure.step("1 · 10 dona xariddan 3 dona kirim qilib, holatni saqlash"):
        prepared = prepare(smartup)
        reference, supplier, product, warehouse = prepared
        source = purchase(smartup, reference, supplier, product)
        received = reference + "R1"
        receive(external, warehouse, product, source, received, 3)
        original = exported(external, wh.purchase_export, "purchase", reference)
        receipt = exported(external, wh.input_export, "input", received)
        check("Dastlabki qoldiq", stock(external, warehouse, product), (3, 3))
    with allure.step("2 · Mavjud bo‘lmagan status kodi bilan boshqa xaridni rad qilish"):
        invalid = reference + "X"
        data = purchase_data(invalid, supplier, product)
        data["status_code"] = "BAD" + reference
        external.expect_rejection(
            wh.purchase_import, {"purchase": [data]}, reference=invalid, reason="A02-24-088",
        )
        check_absent(external, wh.purchase_export, "purchase", invalid)
        check("Xarid rad etilgach", stock(external, warehouse, product), (3, 3))
    with allure.step("3 · Qolgan 7 donani X statusida kirim qilib bo‘lmaydi"):
        number = reference + "R2"
        bad_receipt = receipt_data(warehouse, source, number, 7, status="X")
        external.expect_rejection(
            wh.input_import, {"input": [bad_receipt]}, reference=number,
            reason=r"error input status,\s*input_id=\d+,\s*new_status=X\b",
        )
        check_absent(external, wh.input_export, "input", number)
    with allure.step("4 · Avvalgi xarid va kirim to‘liq saqlangan, qoldiq hamon 3 dona"):
        check("Mavjud xarid", exported(external, wh.purchase_export, "purchase", reference), original)
        check("Mavjud kirim", exported(external, wh.input_export, "input", received), receipt)
        check("Yakuniy qoldiq", stock(external, warehouse, product), (3, 3))


case = business_case(
    run_invalid_documents, "API-12 · Noto‘g‘ri xarid va kirim statuslari qoldiqni o‘zgartirmaydi",
)


@case
def test_12_reject_invalid_documents(smartup):
    run_invalid_documents(smartup)
