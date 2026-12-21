"""API-16 · 10 donadan 2 tasini yetkazib beruvchiga qaytarish"""
from decimal import Decimal

import allure
import pytest

from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints import warehouse as wh
from tests.api.core.public_client import check, evidence, exported, import_one
from tests.api.core.reporting import business_case
from tests.api.helpers.invalid_documents import check_absent
from tests.api.helpers.inventory import stock
from tests.api.helpers.receipts import prepare, purchase_data, purchase_status, receipt_data, receive_purchase
from tests.api.helpers.supplier_returns import save_return, supplier_document


pytestmark = pytest.mark.api_external


def taxed_return(smartup):
    _, external, setup = smartup
    prepared = prepare(smartup)
    ref, supplier, product, warehouse = prepared
    order = purchase_data(ref, supplier, product)
    order["purchase_items"][0].update(price="5600", vat_percent="12", vat_amount="6000")
    with purchase_status(setup) as code:
        import_one(external, wh.purchase_import, "purchase", dict(order, status_code=code))
    saved = exported(external, wh.purchase_export, "purchase", ref)
    item = saved["purchase_items"][0]
    source = positive_id(saved["purchase_id"]), positive_id(item["purchase_item_id"])
    check("QQSli xarid", (Decimal(item["price"]), Decimal(item["vat_percent"]), Decimal(item["vat_amount"])),
          (5600, 12, 6000))
    incoming = receipt_data(warehouse, source, ref + "R", 10)
    import_one(external, wh.input_import, "input", incoming)
    receipt = exported(external, wh.input_export, "input", ref + "R")
    check("QQSli kirim", stock(external, warehouse, product), (10, 10))
    data = supplier_document(prepared, receipt, ref + "V", "C")
    data["return_items"][0].update(price="5600", vat_percent="12", vat_amount="1200")
    identity = save_return(external, prepared, data)
    check("QQSli chiqim", stock(external, warehouse, product), (8, 8))
    evidence("QQSli qaytarim", purchase=source[0], returned=identity, amount=11200, vat=1200, remaining=8)


def run_supplier_return(smartup):
    """1–3. Kirim. 4. Qoralama. 5. Yakunlash. 6. Xato status. 7. QQS."""
    _, external, setup = smartup
    with allure.step("1 · Bitta yetkazib beruvchi va yangi tovar"):
        prepared = prepare(smartup)
        ref, supplier, product, warehouse = prepared
    receive_purchase(smartup, prepared, (10,))
    receipt = exported(external, wh.input_export, "input", ref + "R1")
    number = ref + "V"
    with allure.step("4 · Qoralama qaytarim 10 dona qoldiqni o‘zgartirmaydi"):
        data = supplier_document(prepared, receipt, number, "D")
        identity = save_return(external, prepared, data)
        check("Qoralamadan keyin", stock(external, warehouse, product), (10, 10))
    with allure.step("5 · Shu ID bilan 2 × 5 000 so‘mlik qaytarimni yakunlash"):
        data.update(return_id=identity, status="C")
        check("Qaytarim ID", save_return(external, prepared, data), identity)
        check("Chiqimdan keyin", stock(external, warehouse, product), (8, 8))
    with allure.step("6 · Noto‘g‘ri status yana 2 dona chiqim qilmaydi"):
        bad = supplier_document(prepared, receipt, number + "X", "X")
        external.expect_rejection(wh.supplier_return_import, {"return": [bad]}, reference=bad["external_id"],
                                  reason=r"статус|status|состоян")
        check_absent(external, wh.supplier_return_export, "return", bad["external_id"])
        check("Rad javobidan keyin", stock(external, warehouse, product), (8, 8))
        saved = exported(external, wh.supplier_return_export, "return", number)
        require_fields(saved, return_id=identity, status="C")
    with allure.step("7 · Alohida QQSli xariddan 2 × 5 600, shu jumladan QQS 1 200"):
        taxed_return(smartup)


case = business_case(
    run_supplier_return, "API-16 · 10 donadan 2 tasini yetkazib beruvchiga qaytarish",
)


@case
def test_16_supplier_return(smartup):
    run_supplier_return(smartup)
