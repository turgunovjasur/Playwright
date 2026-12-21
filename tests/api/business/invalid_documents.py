"""Failed warehouse imports must not change previously posted documents."""
import allure

from tests.api.methods import warehouse as wh
from tests.api.core.public_client import check, evidence, exported
from .inventory import stock
from .receipts import prepare, purchase, purchase_data, receipt_data, receive


def check_absent(external, method, kind, number):
    rows = external.rows(method, kind, {"external_id": number})
    field = kind + "_number"
    ids = [row[kind + "_id"] for row in rows
           if row.get("external_id") == number or row.get(field) == number]
    check(f"{kind} · rad etilgan hujjat eksportda yo‘q", ids, [])
    evidence("Hujjat saqlanmadi", kind=kind, number=number)


def run_invalid_documents(smartup):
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
