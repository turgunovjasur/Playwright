"""Count one isolated SKU against its opening balance of ten."""
from dataclasses import replace
import re

import allure

from tests.regression.helpers.retry.checkpoints import value
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.shared.navigation import open_form_from_list
from tests.shared.warehouse_reports import check_report_balances, check_movement_totals


def count_stock(case, product, quantity):
    case = replace(case, product=product["name"], baseline={**case.baseline, "product_id": product["id"]})
    base = OrderPage(case.page)
    warehouse = "Основной склад"
    reference = "I" + case.reference[-8:]
    if not value("count_submitted"):
        check_report_balances(case, {warehouse: {"physical": 10, "booked": 0, "available": 10}}, "Sanoqdan avval", base=base)
    with allure.step("Inventarizatsiyalar ro‘yxatini ochish"):
        base.navigate_to(tab="Склад", name="Инвентаризации")
        base.expect_page(heading="Инвентаризации", url="stocktaking_list")
    if not value("count_submitted"):
        with allure.step("Ombor va sanoq hujjatini tanlash"):
            open_form_from_list(case.page, heading="Инвентаризация (создание)", url=re.compile(r"stocktaking(?:%2[Bb]|\+)add"))
            base.input(label="Номер", value=reference)
            if base.b_input(label="Склад", return_value=True) != warehouse:
                base.b_input(label="Склад", value=warehouse)
            base.b_input(label="Склад", expect_value=warehouse)
        with allure.step(f"Ombordagi 10 donani sanash · haqiqiy miqdor {quantity}"):
            base.click(name="Подбор", exact=True)
            heading = case.page.get_by_role("heading", name="Инвентаризация (подбор)", exact=True)
            picker = case.page.locator("app-type-d-drawer-host").filter(has=heading)
            base.expect_page(heading="Инвентаризация (подбор)", url="stocktaking", root=picker)
            base.grid_controller(search=case.product, root=picker)
            row = base.grid(case.product, root=picker)
            base.input(locator=row.locator('[data-smt-col-key="new_quant"]').get_by_role("textbox"),
                       value=str(quantity), press_tab=True)
            if quantity > 10:
                base.input(locator=row.locator('[data-smt-col-key="income_price"]').get_by_role("textbox"),
                           value="5000", press_tab=True)
            base.click(name="Закрыть", exact=True, root=picker)
            base.confirm_biruni("Выбрать ТМЦ с заполненными данными?")
            base.expect_page(heading="Инвентаризация (создание)", url="stocktaking")
        with allure.step("Sanoqni o‘tkazish"):
            value("count_submitted", reference)
            base.click(name="Провести", exact=True)
            base.confirm_biruni("Провести?")
            base.expect_page(heading="Инвентаризации", url="stocktaking_list")
    base.grid_controller(search=reference)
    base.grid(reference, warehouse, "Проведена")
    check_report_balances(case, {warehouse: {"physical": quantity, "booked": 0, "available": quantity}}, "Sanoqdan keyin")
    check_movement_totals(case, {"Инвентаризация": quantity - 10, "Остаток на конец": quantity})
