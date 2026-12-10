"""A branch supplies the sales warehouse before fulfilling a five-unit order."""
import re
import allure

from tests.regression.helpers.retry.checkpoints import reuse, verified, value
from tests.regression.test_orders.helpers.flows.sales_report import check_order_report
from tests.regression.test_orders.helpers.flows.settlement_order import create_and_archive
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.shared.navigation import open_form_from_list
from tests.shared.list_search import find_list_record
from tests.shared.warehouse_reports import check_report_balances, check_internal_transfer_report, check_movement_totals


def check_warehouses(case, source_qty, destination_qty, stage):
    names = [w["name"] for w in case.workflow["two_warehouses"]["warehouses"]]
    check_report_balances(case, {name: {"physical": qty, "booked": 0, "available": qty}
                                 for name, qty in zip(names, (source_qty, destination_qty), strict=True)}, stage, base=OrderPage(case.page))


def transfer_three(case):
    page, base = case.page, OrderPage(case.page)
    reference = "T" + case.reference[-8:]
    source, destination = (w["name"] for w in case.workflow["two_warehouses"]["warehouses"])
    if not reuse("transfer_opening"):
        check_warehouses(case, 10, 2, "Ko‘chirishdan oldin")
        verified("transfer_opening")
    with allure.step("Ichki ko‘chirishlar ro‘yxatini ochish"):
        base.navigate_to(tab="Склад", name="Внутренние перемещения")
        base.expect_page(heading="Внутренние перемещения", url="movement_list")
    if not value("transfer_sent"):
        with allure.step("Asosiy ombordan sotuv omboriga 3 dona jo‘natish"):
            open_form_from_list(page, heading="Внутреннее перемещение (создание)", url=re.compile(r"movement(?:%2[Bb]|\+)add"))
            base.input(label="Номер перемещения", value=reference)
            base.b_input(label="Со склада", value=source)
            base.b_input(label="На склад", value=destination)
            base.click(name="Далее", exact=True)
            base.b_input(label="Название", value=case.product)
            base.input(label="Кол-во", value="3", press_tab=True)
            base.click(name="Далее", exact=True)
            base.text("Ожидает поступление")
            value("transfer_sent", reference)
            base.click(name="Завершить", exact=True)
            base.confirm_biruni("Сохранить?")
            base.expect_page(heading="Внутренние перемещения", url="movement_list")
    if not value("transfer_received"):
        check_movement_totals(case, {"Внутренние перемещения в пути": 3})
        base.navigate_to(tab="Склад", name="Внутренние перемещения")
        base.expect_page(heading="Внутренние перемещения", url="movement_list")
        find_list_record(base, "movement_list", "movement_number", reference, setting_label="Номер")
        with allure.step("Shu hujjat bo‘yicha sotuv omboriga qabul qilish"):
            row = base.grid(reference, source, destination, "Ожидает поступление")
            row.get_by_text(reference, exact=True).click()
            base.click(name="Статус", exact=True)
            base.click(role="menuitem", name="Завершено", exact=True)
            value("transfer_received", True)
            base.confirm_biruni(f"Изменить статус перемещения № {reference} на Завершено?")
    saved = find_list_record(base, "movement_list", "movement_number", reference, setting_label="Номер")
    base.grid(reference, source, destination, "Завершено")
    check_internal_transfer_report(case, source, destination, str(saved["movement_id"]))
    check_warehouses(case, 7, 5, "Qabuldan keyin")
    check_movement_totals(case, {"Внутренние перемещения в пути": 0, "Остаток на конец": 12})


def sell_from_destination(case):
    destination = case.workflow["two_warehouses"]["warehouses"][1]["name"]
    order_id = create_and_archive(case, key="transfer_sale", quantity=5, amount=35000, warehouse=destination)
    check_warehouses(case, 7, 0, "Sotuvdan keyin")
    check_order_report(case, order_id, [(case.product, 5, 35000)])
