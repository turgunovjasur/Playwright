"""Web purchase and warehouse receipt steps shared by SCN-029 and SCN-030."""
from decimal import Decimal
import re
from urllib.parse import unquote, urlsplit

import allure
from playwright.sync_api import expect

from tests.test_purchases.flows.navigation import next_purchase_step, open_receipts, open_purchases
from tests.shared.amounts import parse_amount
from tests.shared.grid_columns import column_index, grid_columns, grid_labels
from tests.runners.helpers.retry.checkpoints import value
from tests.runners.helpers.retry.reconcile import ui_row
from tests.runners.helpers.retry.state import RetryBlocked
from tests.test_orders.helpers.flows.stock import read_stock
from tests.test_orders.helpers.navigation import OrderPage
from tests.shared.list_search import search_list_by_field
from tests.shared.navigation import open_form_from_list

WAREHOUSE = "Основной склад"


def check_stock(case, quantity):
    case.check(f"{WAREHOUSE}: mavjud, band va erkin qoldiq",
               {"physical": quantity, "booked": 0, "available": quantity}, read_stock(case, WAREHOUSE))


def lookup_prefill(page, endpoint):
    # A2 lookups request up to two candidates to decide whether to preselect one.
    return page.expect_response(lambda r: unquote(urlsplit(r.url).path).endswith(endpoint))


def select_warehouse(base, candidates=None):
    # A single assigned warehouse is already selected on the receipt form.
    if candidates is not None:
        rows = candidates.value.json()["data"]
        if len(rows) == 1 and WAREHOUSE in rows[0]:
            base.b_input(label="Склад", expect_value=WAREHOUSE)
            return
    if base.b_input(label="Склад", return_value=True) != WAREHOUSE:
        base.b_input(label="Склад", value=WAREHOUSE, lookup_route=":warehouses")
    base.b_input(label="Склад", expect_value=WAREHOUSE)


def guard_submit(document, reference):
    # On retry the prior UI submit may have reached the server even if the response was lost.
    key = document + "_submit"
    if value(key):
        raise RetryBlocked(f"{document} {reference}: avvalgi yuborish yakuni tasdiqlanmagan")
    value(key, reference)


def start_purchase(case, supplier, *, with_receipt=False, order=None, payment_type=None, extra_cost=False):
    """Fill the purchase header from the list and advance to its inventory lines."""
    base = OrderPage(case.page)
    open_form_from_list(case.page, heading="Закупка (создание)", url=re.compile(r"purchase(?:%2[Bb]|\+)add"),
                        button="Создать закуп")
    base.b_input(label="Валюта", expect_value="Узбекский сум")
    if order:
        order_label = re.compile(r"^\s*(?:Основание\s*·\s*)?Заказ на закупку\s*\*?\s*$", re.IGNORECASE)
        base.b_input(label=order_label, search_text=order, exact=False, stop_after_select=True)
    else:
        base.b_input(label="Поставщик", value=supplier)
    if payment_type:
        base.b_input(label="Тип оплаты", value=payment_type)
    base.input(label="Номер счет-фактуры", value=case.reference)
    base.checkbox(label="С поступлением на склад", checked=with_receipt)
    if with_receipt:
        select_warehouse(base)
    if extra_cost:
        base.checkbox(label="Внести дополнительные расходы", checked=True)
        base.checkbox(label="С поступлением на склад", expect_checked=with_receipt)
    next_purchase_step(base, "ТМЦ")


def post_purchase(case, supplier, lot, *, with_receipt=False, order=None, quantity=10, payment_type=None,
                  status="Завершено"):
    page, base = case.page, OrderPage(case.page)
    with allure.step("Xaridlar ro‘yxatini ochish"):
        open_purchases(base)
    number = value("purchase_number")
    if not number and value("purchase_submit") == case.reference:
        # Submit may have succeeded before the filtered list was read.
        # Reconcile this invoice before reopening the purchase form.
        saved = ui_row(page, "anor/mkw/purchase/purchase_list:table",
                       ["purchase_id", "invoice_number", "purchase_number", "supplier_name",
                        "status_name", "posted"], "invoice_number", case.reference)
        if not saved or not saved["purchase_number"] or saved["posted"] != "Y":
            raise RetryBlocked("Avval yuborilgan xarid hisob-faktura raqami bo‘yicha tasdiqlanmadi")
        case.check("Hisob-fakturaning yetkazib beruvchisi va holati",
                   (supplier, status), (saved["supplier_name"], saved["status_name"]))
        number = value("purchase_number", str(saved["purchase_number"]))
    if number:
        search_list_by_field(base, "purchase_list", "supplier_name", supplier, setting_label="Поставщик")
        base.grid(number, supplier, status, str(quantity * 5000))
        return number
    with allure.step("Xarid yaratish va ombor qabul usulini belgilash"):
        start_purchase(case, supplier, with_receipt=with_receipt, order=order, payment_type=payment_type)
        if order:
            base.b_input(label="Название", expect_value=case.product)
            base.input(label="Номер карточки", expect_value=lot)
            base.input(label="Кол-во", expect_value=str(quantity))
            base.input(label="Цена", expect_value="5000")
        else:
            base.b_input(label="Название", value=case.product)
            base.input(label="Номер карточки", value=lot)
            base.input(label="Кол-во", value=str(quantity), press_tab=True)
            base.input(label="Цена", value="5000", press_tab=True)
        next_purchase_step(base, "Завершение")
        base.text("Статья расходов для услуги", "Провести")
        if status != "Завершено":
            base.ui_select(label="Статус", value=status)
        base.input(label="ИТОГО", expect_value=str(quantity * 5000))
        base.input(label="Поставщик", expect_value=supplier)
        base.input(label="Номер счет-фактуры", expect_value=case.reference)
        base.grid(case.product, lot, str(quantity), "5 000", str(quantity * 5000))
    with allure.step("Xaridni o‘tkazish va raqamini ro‘yxatdan olish"):
        guard_submit("purchase", case.reference)
        base.click(name="Провести", exact=True)
        base.confirm_biruni("Провести?")
        base.expect_page(heading="Закупки", url="purchase_list")
        columns = grid_columns(page, {"number": "Номер закупки", "supplier": "Поставщик",
                                  "total": "Сумма", "status": "Статус"})
        search_list_by_field(base, "purchase_list", "supplier_name", supplier, setting_label="Поставщик")
        row = base.grid(supplier, status)
        expect(base.grid_cell(row, columns["supplier"])).to_have_text(supplier)
        total = base.grid_cell(row, columns["total"], return_value=True, remove_spaces=True)
        case.check("Saqlangan xarid summasi", Decimal(quantity * 5000), parse_amount(total))
        number = base.grid_cell(row, columns["number"], return_value=True).strip()
        case.check("Xarid raqami mavjud", True, bool(number))
        value("purchase_number", number)
        return number


def open_receipt(case, *, number=None, extra_cost=False):
    base = OrderPage(case.page)
    with allure.step("Ombor kirimlari ro‘yxatini ochish"):
        open_receipts(base)
    with allure.step("Kirim yaratish formasida asosiy omborni tanlash"):
        with lookup_prefill(case.page, "input+add:warehouses") as candidates:
            open_form_from_list(case.page, heading="Поступление ТМЦ на склад (создание)",
                                url=re.compile(r"input(?:%2[Bb]|\+)add"))
        if number:
            base.input(label="Номер", value=number)
        select_warehouse(base, candidates)
        if extra_cost:
            base.checkbox(label="Внести дополнительные расходы", checked=True)
        # Some receipt forms already show the purchase picker on the first step.
        if not case.page.get_by_placeholder("Поиск закупки", exact=True).is_visible():
            base.click(name="Далее", exact=True)
        base.text("Документ закупки")


def allocate_expense(base, number, article, amount):
    """Select the expense and distribute it across the current document's items."""
    search = base.b_input(placeholder="Поиск дополнительного расхода", action="search", search_text=number)
    # The sticky footer overlaps the only result at desktop height.
    search.press("ArrowDown")
    search.press("Enter")
    base.grid(number, article, str(amount))
    base.click(name="Распределить расходы по ТМЦ", exact=True)


def post_receipt(case, supplier, purchase_number, lot, receipt, *, quantity=10, remaining=10, expense=None,
                 invoice=None, for_mobile=False):
    base = OrderPage(case.page)
    open_receipt(case, number=receipt, extra_cost=expense is not None)
    with allure.step(f"{purchase_number} xarididan qolgan {remaining} donaning {quantity} donasini tanlash"):
        base.b_input(placeholder="Поиск закупки", search_text=purchase_number, exact=False,
                     option_contains=(supplier, invoice or case.reference), stop_after_select=True)
        base.input(label="Номер закупки", expect_value=purchase_number)
        base.input(label="Поставщик", expect_value=supplier)
        row = base.grid(case.product, lot)
        base.input(placeholder=f"{remaining} / 10", root=row, value=str(quantity), press_tab=True)
        next_purchase_step(base, "Дополнительные расходы" if expense else "Завершение")
        if expense:
            number, article, amount = expense
            allocate_expense(base, number, article, amount)
            base.text(re.compile(rf"Распределение\s*(?:дополнительного расхода\s*№|·)\s*{re.escape(number)}(?!\d)"))
            next_purchase_step(base, "Завершение")
        base.text("Статус", "Завершить")
        base.input(label="Номер", expect_value=receipt)
        base.input(label="Склад", expect_value=WAREHOUSE)
        row = base.grid(case.product, lot, str(quantity), "5 000", str(quantity * 5000))
        if expense:
            # purchase_extra_cost_amount belongs to the purchase. The receipt's
            # own allocation is in extra_costs, keyed by expense document number.
            grid = case.page.locator("main smt-table:visible, main smt-data-table:visible").first
            labels = grid_labels(grid)
            details = "Дополнительные расходы"
            if details in labels:
                raw = base.grid_cell(row, column_index(labels, details), return_value=True)
                document, _, allocated = raw.partition(":")
                case.check("Kirimga biriktirilgan xarajat raqami", number, document.strip())
            else:
                # In the amount-only layout the allocation step identifies the document.
                raw = base.grid_cell(row, column_index(labels, "Сумма дополнительных расходов"), return_value=True)
                allocated = raw.removeprefix(number + ":")
            case.check("Kirimdagi qo‘shimcha xarajat summasi", amount, parse_amount(allocated))
        status = "Новое" if for_mobile else "Завершено"
        base.ui_select(label="Статус", value=status)
    with allure.step(f"{quantity} donalik kirimni «{status}» holatida saqlash"):
        guard_submit("receipt_" + receipt, receipt)
        base.click(name="Завершить", exact=True)
        base.confirm_biruni('Сохранить в состоянии "Новое"?' if for_mobile else "Завершить?")
        base.expect_page(heading="Поступления ТМЦ на склад", url="input_list")
    with allure.step("Saqlangan kirimni raqami bo‘yicha tekshirish"):
        grid_columns(case.page, {"number": "Номер"})
        search_list_by_field(base, "input_list", "input_number", receipt, setting_label="Номер")
        base.grid(receipt, supplier, WAREHOUSE, status, str(quantity * 5000))
