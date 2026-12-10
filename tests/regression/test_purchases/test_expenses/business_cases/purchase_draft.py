"""SCN-036. Keep a posted expense on a draft purchase after changing its quantities."""
import re

import allure

from tests.regression.helpers.retry.checkpoints import value
from tests.regression.test_orders.helpers.flows.settlement import _columns
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.regression.test_purchases.flows.expenses import post_expense
from tests.regression.test_purchases.flows.receipts import guard_submit
from tests.shared.list_search import search_list_by_field
from tests.shared.warehouse_reports import material_report
from tests.shared.navigation import open_form_from_list


def check_allocation(base, products, amounts):
    for product, amount in zip(products, amounts, strict=True):
        row = base.grid(product, root="main")
        base.input(locator=row.get_by_role("textbox"), expect_value=str(amount))


def check_unreceived_draft(case, products, view):
    with allure.step("Material hisoboti · qoralamadagi uchta mahsulot kirim qilinmagan"):
        rows = material_report(case.page)
        header = next(i for i, row in enumerate(rows) if "Название" in row and "Основной склад" in row)
        index = rows[header].index("Название")
        case.check("Qoralama mahsulotlari ombor qoldig‘iga kirmagan", [],
                   [row[index] for row in rows[header + 1:] if row[index] in products])
    case.page.goto(view)
    OrderPage(case.page).expect_page(heading="Закупка (просмотр)", url="purchase_view")


def check_draft_expense(case, products):
    base = OrderPage(case.page)
    supplier = case.workflow["purchase_supplier"]
    expense, article = post_expense(case, "Кол-во")
    base.navigate_to(tab="Склад", name="Закупки")
    base.expect_page(heading="Закупки", url="purchase_list")
    if not value("draft_created"):
        with allure.step("Uch mahsulotni 1, 2 va 3 donadan qoralamaga kiritish"):
            open_form_from_list(case.page, heading="Закупка (создание)", url=re.compile(r"purchase(?:%2[bB]|\+)add"),
                                button="Создать закуп")
            base.b_input(label="Поставщик", value=supplier)
            base.input(label="Номер счет-фактуры", value=case.reference)
            base.checkbox(label="С поступлением на склад", checked=False)
            base.checkbox(label="Внести дополнительные расходы", checked=True)
            base.checkbox(label="С поступлением на склад", expect_checked=False)
            base.click(name="Далее", exact=True)
            for index, product in enumerate(products):
                base.b_input(label="Название", row_index=index, value=product)
                base.input(label="Номер карточки", row_index=index, value=f"{case.reference}-{index + 1}")
                base.input(label="Кол-во", row_index=index, value=str(index + 1), press_tab=True)
                base.input(label="Цена", row_index=index, value="1000", press_tab=True)
            base.click(name="Далее", exact=True)
        with allure.step("3 000 so‘mni mahsulotlar miqdoriga ko‘ra taqsimlash"):
            search = base.b_input(placeholder="Поиск дополнительного расхода", action="search", search_text=expense)
            search.press("ArrowDown")
            search.press("Enter")
            base.grid(expense, article, "3 000")
            base.click(name="Распределить расходы по ТМЦ", exact=True)
            check_allocation(base, products, (500, 1000, 1500))
            base.click(name="Далее", exact=True)
            base.input(label="ИТОГО", expect_value="9000")
            base.ui_select(label="Статус", value="Черновик")
            guard_submit("create_draft", case.reference)
            base.click(name="Сохранить", exact=True)
            base.confirm_biruni("Сохранить?")
            base.expect_page(heading="Закупки", url="purchase_list")
            value("draft_created", True)
    with allure.step("Saqlangan qoralamadan dastlabki xarajatni qayta o‘qish"):
        search_list_by_field(base, "purchase_list", "supplier_name", supplier)
        columns = _columns(case.page, {"number": "Номер закупки"})
        row = base.grid(supplier, "Черновик")
        base.grid_cell(row, columns["number"]).click()
        base.click(name="Просмотреть", exact=True)
        base.expect_page(heading="Закупка (просмотр)", url="purchase_view")
        base.tab(name="Дополнительные расходы")
        base.grid(expense, article, "Кол-во", "3 000")
    view = case.page.url
    check_unreceived_draft(case, products, view)
    with allure.step("Ikkinchi mahsulotni 4 donaga o‘zgartirish va taqsimotni tekshirish"):
        base.click(name="Изменить", exact=True)
        base.expect_page(heading="Закупка (изменение)", url=re.compile(r"purchase(?:%2[bB]|\+)edit"))
        base.input(label="Номер счет-фактуры", expect_value=case.reference)
        base.click(name="Далее", exact=True)
        base.b_input(label="Название", row_index=1, expect_value=products[1])
        base.input(label="Кол-во", row_index=1, value="4", press_tab=True)
        base.click(name="Далее", exact=True)
        base.grid(expense, article, "3 000")
        check_allocation(base, products, (375, 1500, 1125))
        base.click(name="Далее", exact=True)
        base.input(label="ИТОГО", expect_value="11000")
        guard_submit("edit_draft", case.reference)
        base.click(name="Сохранить", exact=True)
        base.confirm_biruni("Сохранить?")
        base.expect_page(heading="Закупка (просмотр)", url="purchase")
        base.tab(name="Дополнительные расходы")
        base.grid(expense, article, "Кол-во", "3 000")
    check_unreceived_draft(case, products, view)
    with allure.step("Qayta ochilgan qoralamada 1/4/3 dona va 375/1500/1125 so‘m"):
        base.click(name="Изменить", exact=True)
        base.expect_page(heading="Закупка (изменение)", url=re.compile(r"purchase(?:%2[bB]|\+)edit"))
        base.input(label="Номер счет-фактуры", expect_value=case.reference)
        base.click(name="Далее", exact=True)
        for index, (product, quantity) in enumerate(zip(products, (1, 4, 3), strict=True)):
            base.b_input(label="Название", row_index=index, expect_value=product)
            base.input(label="Кол-во", row_index=index, expect_value=str(quantity))
        base.click(name="Далее", exact=True)
        base.grid(expense, article, "3 000")
        check_allocation(base, products, (375, 1500, 1125))
