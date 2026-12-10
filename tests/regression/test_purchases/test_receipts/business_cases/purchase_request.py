"""SCN-033. Preserve the request, supplier, lot, quantity and price through receipt."""
from decimal import Decimal
import re

from tests.regression.helpers.retry.checkpoints import reuse, value, verified
from tests.regression.test_orders.helpers.flows.settlement_order import create_and_archive, verify_balances
from tests.regression.test_orders.helpers.flows.stock import read_stock
from tests.regression.test_purchases.flows.reports import check_receipt_report, check_supply_reports, check_sale_reports
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.regression.test_purchases.test_receipts.business_cases.receipts import check_automatic_document, check_exhausted
from tests.regression.test_purchases.flows.receipts import WAREHOUSE, guard_submit, lookup_prefill, post_purchase, check_stock
from tests.shared.navigation import open_form_from_list


def purchase_request(case):
    base = OrderPage(case.page)
    supplier = case.workflow["purchase_supplier"]
    request, order, lot = ("Q" + case.reference, "O" + case.reference, "L" + case.reference)
    request_id = value("request_id")
    if not reuse("request_accepted"):
        base.navigate_to(tab="Склад", name="Запросы на закупку")
        base.expect_page(heading="Запросы на закупку", url="purchase_request_list")
        open_form_from_list(case.page, heading="Запрос на закупку (создание)", url=re.compile(r"purchase_request(?:%2[bB]|\+)add"))
        base.input(label="Номер", value=request)
        base.b_input(label="Название", value=case.product)
        base.input(label="Кол-во", value="3", press_tab=True)
        base.text("Общее кол-во: 3")
        guard_submit("purchase_request", request)
        base.click(name="Сохранить", exact=True)
        with lookup_prefill(case.page, "purchase_request+add$save") as submitted:
            base.confirm_biruni("Сохранить?")
        saved = submitted.value.json()
        case.check("Saqlangan so‘rov raqami", request, saved["request_number"])
        request_id = value("request_id", str(saved["request_id"]))
        base.expect_page(heading="Запросы на закупку", url="purchase_request_list")
        base.grid_controller(search=request)
        base.grid(request, "Новый", click=True)
        base.click(name="Статус", exact=True)
        base.click(role="menuitem", name="Принято", exact=True)
        base.confirm_biruni("Изменить статус")
        base.grid(request, "Принят")
        check_stock(case, 0)
        verified("request_accepted")
    if not reuse("order_accepted"):
        base.navigate_to(tab="Склад", name="Заказы на закупку")
        base.expect_page(heading="Заказы на закупку", url="order_list")
        open_form_from_list(case.page, heading="Заказ на закупку (создание)", url="order_add")
        base.b_input(label="Валюта", expect_value="Узбекский сум")
        base.click(name="Далее", exact=True)
        base.b_input(placeholder="Поиск запроса на закупку", search_text=request, exact=False, stop_after_select=True)
        base.grid(case.product, "3")
        if base.b_input(label="Поставщик", return_value=True) != supplier:
            base.b_input(label="Поставщик", value=supplier)
        base.b_input(label="Поставщик", expect_value=supplier)
        base.click(name="Далее", exact=True)
        base.text("Поставщики:", supplier)
        base.input(label="Номер карточки", value=lot)
        base.input(label="Цена", value="5000", press_tab=True)
        base.click(name="Далее", exact=True)
        base.input(label="Номер заказа", value=order)
        base.input(label="ИТОГО в валюте", expect_value="15000")
        base.ui_select(label="Статус", value="Принят")
        base.grid(case.product, lot, "3", "5 000", "15 000")
        guard_submit("purchase_order", order)
        base.click(name="Завершить", exact=True)
        base.confirm_biruni("Завершить?")
        base.expect_page(heading="Заказы на закупку", url="order_list")
        base.grid_controller(search=order)
        base.grid(order, supplier, "15 000", "Принято")
        check_stock(case, 0)
        verified("order_accepted")
    purchase = post_purchase(case, supplier, lot, order=order, quantity=3, with_receipt=True)
    receipt = check_automatic_document(case, supplier, 15000, read_number=True)
    check_stock(case, 3)
    check_exhausted(case, purchase)
    ids = check_receipt_report(case, purchase, [(receipt, 3, 15000)])
    check_supply_reports(case, request_id, ids["purchase_id"])
    case.workflow["supply"] = {"request": request, "request_id": request_id, "order": order,
                               "purchase": purchase, "receipt": receipt, "lot": lot, **ids}
    case.checkpoint()


def sell_received_lot(case):
    supply = case.workflow["supply"]
    lot = supply["lot"]
    if not reuse("before_sale"):
        check_stock(case, 3)
        case.check(f"{lot} sotuvdan oldin", {"physical": 3, "available": 3, "booked": 0},
                   read_stock(case, WAREHOUSE, lot=lot))
        verify_balances(case, debt=0, prepayment=0, debts={})
        verified("before_sale")
    identity = create_and_archive(case, key="sale", quantity=2, amount=14000, lot=lot)
    check_stock(case, 1)
    case.check(f"{lot} sotuvdan keyin", {"physical": 1, "available": 1, "booked": 0},
               read_stock(case, WAREHOUSE, lot=lot))
    verify_balances(case, debt=14000, prepayment=0, debts={identity: Decimal(14000)})
    check_sale_reports(case, identity)
