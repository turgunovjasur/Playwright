"""Failed warehouse imports must not change previously posted documents."""
import allure

from .client import check, evidence
from .inventory import stock
from .receipts import (
    WAREHOUSE, confirm_stock, exported, prepare, purchase, purchase_data,
    receipt_data, receive,
)


def check_absent(external, web, kind, number):
    rows = external.rows(WAREHOUSE + kind + "$export", kind, {"external_id": number})
    field = kind + "_number"
    ids = [row[kind + "_id"] for row in rows
           if row.get("external_id") == number or row.get(field) == number]
    check(f"{kind} · rad etilgan hujjat eksportda yo‘q", ids, [])
    saved = web.table(f"anor/mkw/{kind}/{kind}_list:table", [kind + "_id", field],
                      filters=[field, "=", number])
    check(f"{kind} · rad etilgan hujjat ro‘yxatda yo‘q", saved, [])
    evidence("Hujjat saqlanmadi", kind=kind, number=number)


def run_invalid_documents(smartup, open_web):
    _, external, web = smartup
    with allure.step("1 · 10 dona xariddan 3 dona kirim qilib, holatni saqlash"):
        prepared = prepare(smartup)
        reference, supplier, product, warehouse = prepared
        source = purchase(smartup, reference, supplier, product)
        received = reference + "R1"
        receive(external, warehouse, product, source, received, 3)
        original = exported(external, WAREHOUSE + "purchase", "purchase", reference)
        receipt = exported(external, WAREHOUSE + "input", "input", received)
        check("Dastlabki qoldiq", stock(external, warehouse, product), (3, 3))
    page = open_web()
    confirm_stock(page, prepared, 3)
    with allure.step("2 · Mavjud bo‘lmagan status kodi bilan boshqa xaridni rad qilish"):
        invalid = reference + "X"
        data = purchase_data(invalid, supplier, product)
        data["status_code"] = "BAD" + reference
        external.expect_rejection(
            WAREHOUSE + "purchase$import", {"purchase": [data]}, reference=invalid, reason="A02-24-088",
        )
        check_absent(external, web, "purchase", invalid)
        check("Xarid rad etilgach", stock(external, warehouse, product), (3, 3))
    with allure.step("3 · Qolgan 7 donani X statusida kirim qilib bo‘lmaydi"):
        number = reference + "R2"
        bad_receipt = receipt_data(warehouse, source, number, 7, status="X")
        external.expect_rejection(
            WAREHOUSE + "input$import", {"input": [bad_receipt]}, reference=number,
            reason=r"error input status,\s*input_id=\d+,\s*new_status=X\b",
        )
        check_absent(external, web, "input", number)
    with allure.step("4 · Avvalgi xarid va kirim to‘liq saqlangan, qoldiq hamon 3 dona"):
        check("Mavjud xarid", exported(external, WAREHOUSE + "purchase", "purchase", reference), original)
        check("Mavjud kirim", exported(external, WAREHOUSE + "input", "input", received), receipt)
        check("Yakuniy qoldiq", stock(external, warehouse, product), (3, 3))
    confirm_stock(page, prepared, 3)
