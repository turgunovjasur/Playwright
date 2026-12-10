"""SCN-035. Complete the unmarked goods receipt through the mobile warehouse service."""
from decimal import Decimal

import allure
from tests.shared.warehouse_reports import check_movement_totals, check_writeoff_report
from tests.regression.test_purchases.flows.reports import check_material_report

from tests.regression.helpers.retry.checkpoints import reuse, value, verified
from tests.regression.test_orders.helpers.flows.settlement import _columns
from tests.regression.test_orders.helpers.flows.stock import read_stock
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.regression.test_purchases.flows.receipts import WAREHOUSE, guard_submit, post_receipt
from tests.shared.list_search import search_list_by_field
from tests.smoke.test_groups.test_visit_grup.flow_visit.flow_mobile_authorization import (
    authorize_mobile, request_mobile_business,
)


def mobile_call(mobile, action, **payload):
    response = request_mobile_business(mobile, "POST", "/b/anor/mph/mkw/" + action, json=payload)
    mobile.api.require_success(response, operation=action)
    if response.content.strip():
        return mobile.api.response_json(response, operation=action)


def verify_loss(case, mobile, purchase, supplier):
    action = "purchase_writeoff:"
    documents = mobile_call(mobile, action + "purchase_writeoffs")
    document, = [row for row in documents if row["purchase_number"] == purchase["number"]
                 and row["supplier_name"] == supplier]
    ids = {"writeoff_id": document["writeoff_id"], "purchase_id": document["purchase_id"]}
    detail = mobile_call(mobile, action + "purchase_writeoff_items", writeoff_id=ids["writeoff_id"])
    item, = detail["products"]
    case.check("Mobil hisobdan chiqarish hujjati, partiyasi va miqdori",
               (purchase["number"], supplier, "N", str(case.baseline["product_id"]), purchase["lot"], 2),
               (detail["purchase_number"], detail["supplier_name"], detail["with_marking"],
                str(item["product_id"]), item["card_code"], Decimal(item["plan"])))
    guard_submit("verify_mobile_writeoff", ids["writeoff_id"])
    mobile_call(mobile, action + "purchase_writeoff_item_marking_save", **ids, items=[])
    value("verified_purchase_id", ids["purchase_id"])
    verified("mobile_writeoff_verified")
    return ids["purchase_id"]


def complete_receipt(case, mobile, receipt, purchase, purchase_id):
    documents = mobile_call(mobile, "input:inputs")
    doc, = [row for row in documents if row["input_number"] == receipt
            and str(row["warehouse_id"]) == str(case.baseline["warehouse_id"])]
    input_id = doc["input_id"]
    detail = mobile_call(mobile, "input:input_items", input_id=input_id)
    item, = detail["input_items"]
    case.check("Mobil kirim aynan shu xarid va partiyaga tegishli",
               (purchase_id, purchase["number"], str(case.baseline["product_id"]), purchase["lot"], 10),
               (item["purchase_id"], item["purchase_number"], str(item["product_id"]),
                item["card_code"], Decimal(item["quantity"])))
    facts = {"input_id": input_id, "input_items": [
        {"input_item_id": item["input_item_id"], "fact_quantity": 10, "markings": []},
    ]}
    mobile_call(mobile, "input:save", **facts)
    saved, = mobile_call(mobile, "input:input_items", input_id=input_id)["input_items"]
    case.check("Kirimning saqlangan haqiqiy miqdori", (item["input_item_id"], 10),
               (saved["input_item_id"], Decimal(saved["fact"])))
    guard_submit("complete_mobile_receipt", input_id)
    mobile_call(mobile, "input:complete", **facts)
    verified("mobile_receipt_completed")


def mobile_writeoff(case):
    base = OrderPage(case.page)
    purchase = case.workflow["writeoff_purchase"]
    supplier = case.workflow["purchase_supplier"]
    receipt = "M" + case.reference
    if not reuse("mobile_receipt_ready"):
        post_receipt(case, supplier, purchase["number"], purchase["lot"], receipt,
                     invoice=purchase["invoice"], for_mobile=True)
        verified("mobile_receipt_ready")
    if not reuse("mobile_receipt_completed"):
        baseline = case.baseline
        mobile = authorize_mobile()
        try:
            case.check("Mobil sessiya foydalanuvchisi va filiali",
                       (str(baseline["user_id"]), str(baseline["filial_id"])),
                       (str(mobile.session.user_id), str(mobile.session.filial_id)))
            with allure.step("Mobil omborda 2 dona hisobdan chiqarishni tasdiqlash"):
                if reuse("mobile_writeoff_verified"):
                    purchase_id = value("verified_purchase_id")
                else:
                    purchase_id = verify_loss(case, mobile, purchase, supplier)
            with allure.step("Mobil omborda 10 dona qabul qilish va hujjatni yakunlash"):
                complete_receipt(case, mobile, receipt, purchase, purchase_id)
        finally:
            mobile.api.session.close()

    with allure.step("Webda kirim va hisobdan chiqarish hujjatlari yakunlanganini tekshirish"):
        base.navigate_to(tab="Склад", name="Поступления ТМЦ на склад")
        base.expect_page(heading="Поступления ТМЦ на склад", url="input_list")
        _columns(case.page, {"number": "Номер"}, search_name="Номер")
        search_list_by_field(base, "input_list", "input_number", receipt)
        base.grid(receipt, supplier, WAREHOUSE, "Завершено", "50 000")
        base.navigate_to(tab="Склад", name="Закупки")
        base.expect_page(heading="Закупки", url="purchase_list")
        base.click(role="link", name="Списания при закупке", exact=True)
        base.expect_page(heading="Списания при закупке", url="purchase_writeoff_list")
        _columns(case.page, {"number": "Номер"}, search_name="Номер")
        search_list_by_field(base, "purchase_writeoff_list", "writeoff_number", purchase["invoice"])
        base.grid(purchase["invoice"], purchase["number"], supplier, "Завершено")
    case.check(f"{WAREHOUSE}, {purchase['lot']}: 10 dona kirimdan 2 dona chiqim",
               {"physical": 8, "available": 8, "booked": 0},
               read_stock(case, WAREHOUSE, lot=purchase["lot"]))
    check_movement_totals(case, {"Поступления ТМЦ на склад": 10, "Списание": -2, "Остаток на конец": 8})
    check_material_report(case, 8)
    check_writeoff_report(case)
