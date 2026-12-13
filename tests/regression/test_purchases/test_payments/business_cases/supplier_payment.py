"""SCN-032. Partial and final cash payments and offset for one supplier."""
import re
from urllib.parse import unquote, urlsplit

import allure
from playwright.sync_api import expect

from tests.regression.helpers.retry.checkpoints import reuse, value, verified
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.regression.test_purchases.flows.receipts import guard_submit, post_purchase, check_stock
from tests.regression.test_purchases.flows.supplier_accounts import apply_advance, check_accounts
from tests.shared.list_search import find_list_record
from tests.shared.navigation import open_form_from_list
from tests.shared.settlement_reports import check_supplier_reconciliation
from tests.regression.test_purchases.flows.reports import supplier_purchase_id


def post_payment(case, supplier, number, amount):
    base = OrderPage(case.page)
    with allure.step(f"{number} hujjati orqali {amount} so‘m to‘lash"):
        base.navigate_to(tab="Финансы", name="Оплаты поставщикам")
        base.expect_page(heading="Оплаты поставщикам", url="cashout_list")
        if not value("cashout_id_" + number):
            open_form_from_list(case.page, heading="Оплата поставщику (создание)", url=re.compile(r"cashout(?:%2[bB]|\+)add"))
            base.input(label="Номер оплаты", value=number)
            base.b_input(label="Поставщик", value=supplier)
            base.b_input(label="Тип оплаты", value="Наличные деньги")
            base.b_input(label="Тип оплаты", expect_value="Наличные деньги")
            base.b_input(label="Касса", value="Основная касса")
            expect(base.input(label="Баланс")).to_have_value(re.compile(r".*\d.*"))
            base.input(label="Сумма", value=str(amount), press_tab=True)
            base.input(label="Сумма", expect_value=str(amount))
            guard_submit("cashout_" + number, number)
            base.click(name="Провести", exact=True)
            with case.page.expect_response(lambda r: unquote(urlsplit(r.url).path).endswith("/cashout+add$save_post")) as saved:
                base.confirm_biruni("Провести?")
            case.check("Saqlangan to‘lov raqami", number, saved.value.json()["cashout_number"])
            value("cashout_id_" + number, saved.value.json()["cashout_id"])
            # Posting resets the drawer for the next cashout. Close it to read the list.
            base.click(name="Закрыть", exact=True)
            base.expect_page(heading="Оплаты поставщикам", url="cashout_list")
        base.grid_controller(search=number)
        base.grid(number, supplier, str(amount), "Да")


def cash_operation_id(case, supplier, amount):
    base = OrderPage(case.page)
    with allure.step(f"{supplier} uchun {amount} so‘mlik kassa chiqimini topish"):
        base.navigate_to(tab="Финансы", name="Кассовые документы")
        base.expect_page(heading="Кассовые документы", url="mkcs/cash/operation_list")
        record = find_list_record(base, "operation_list", "corr_person_name", supplier,
                                  setting_label="Контрагент", also_match={
                                      "expense_amount": str(amount), "currency_name": "Узбекский сум",
                                      "posted": "Y",
                                  })
        case.check("O‘tkazilgan kassa chiqimi topildi", True, bool(record))
        operation_id = str(record["operation_id"])
        case.check("Kassa chiqimi hujjatining IDsi bor", True, operation_id.isdecimal())
        return operation_id


def supplier_payment(case):
    supplier = case.workflow["purchase_supplier"]
    number = post_purchase(case, supplier, "L" + case.reference, payment_type="Наличные деньги")
    purchase_id = supplier_purchase_id(case, supplier, number)
    if not reuse("opening_debt"):
        check_accounts(case, supplier, debt=50000, advance=0)
        check_supplier_reconciliation(case, supplier, purchase_id, {})
        verified("opening_debt")
    remaining = 50000
    payments = {}
    for amount in (20000, 30000):
        number = case.reference + "-" + str(amount)
        if not reuse(number + "_offset"):
            if not reuse(number + "_cashout"):
                post_payment(case, supplier, number, amount)
                check_accounts(case, supplier, debt=remaining, advance=amount)
                verified(number + "_cashout")
            apply_advance(case, supplier, number)
            verified(number + "_offset")
        operation_id = cash_operation_id(case, supplier, amount)
        payments[f"Кассовые документы: {operation_id} (Расход)"] = amount
        remaining -= amount
        if not reuse(number + "_balance"):
            check_accounts(case, supplier, debt=remaining, advance=0)
            check_supplier_reconciliation(case, supplier, purchase_id, payments)
            verified(number + "_balance")
    check_accounts(case, supplier, debt=0, advance=0)
    check_stock(case, 0)
