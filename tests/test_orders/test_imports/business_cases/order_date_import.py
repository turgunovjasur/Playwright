"""C01. Eski Заказы → Создать → Импорт по датам, bitta buyurtma sanasi va ikki yetkazish sanasi."""
import re

import allure
from playwright.sync_api import expect

from tests.test_orders.helpers.flows.order import client_order_rows
from tests.test_orders.helpers.navigation import open_order_list, OrderPage
from tests.shared.amounts import parse_amount
from tests.shared.grid_columns import column_index, grid_labels
from tests.api.core.client import positive_id
from tests.runners.helpers.preparation.stock_guard import require_available
from tests.runners.helpers.retry.checkpoints import value
from tests.runners.helpers.retry.state import RetryBlocked
from tests.test_orders.helpers.auth_recovery import ModuleSetupState
from tests.test_orders.helpers.flows.mixed_units import check_line
from tests.test_orders.helpers.flows.order_goods_import import client_order_ids
from tests.shared.navigation import ORDER_VIEW_BUTTON_NAME
from tests.test_orders.helpers.flows.order_import import (
    QUANTITY, open_order_import, order_import_columns, order_import_workbook, preview_order_import, save_order_import,
)

DATE = "Дата доставки"
FIELDS = ("Рабочая зона", "Штат", "Клиент", "Склад", "ИД типа цены", "ТМЦ",
          "Тип ТМЦ", "Балансовый", QUANTITY, "Дата и время заказа", DATE)


def _workbook(case, catalog, state, delivery_dates):
    """Joriy ustun raqamlari, identifikator rejimlari va birinchi qatorga mos fayl tuzish."""
    page, base = case.page, OrderPage(case.page)
    columns, start = order_import_columns(base, (*FIELDS, "Тип оплаты"), optional=("Тип оплаты",))
    baseline = case.baseline
    ids = {"Рабочая зона": baseline["room_id"], "Штат": baseline["robot_id"], "Клиент": case.client_id,
           "Склад": baseline["warehouse_id"], "ТМЦ": baseline["product_id"]}
    if "Тип оплаты" in columns:
        ids["Тип оплаты"] = baseline["payment_type_id"]
    codes = {"Рабочая зона": state.payload("room")["code"], "Штат": state.payload("robot")["code"],
             "Клиент": case.workflow["client"]["code"], "ТМЦ": catalog["goods"]["code"]}
    fields = {"ИД типа цены": int(baseline["price_type_id_uzb"]), "Тип ТМЦ": "G", "Балансовый": "Y",
              "Дата и время заказа": delivery_dates[0] + " 11:30:00"}
    for label, identity in ids.items():
        control = page.locator("smt-control").filter(has=page.get_by_text(label, exact=True))
        selected = control.locator('input[type="radio"]:checked')
        expect(selected).to_have_count(1)
        mode = selected.input_value()
        if mode == "id":
            fields[label] = int(identity)
            continue
        if mode != "code":
            raise RetryBlocked(f"{label}: QA yozuvi uchun alohida lokal kod tayyorlanmagan")
        if label == "Склад":
            codes[label] = state.user().model("anor/mkw/warehouse_view", warehouse_id=identity).get("code")
        if label == "Тип оплаты":
            payment = state.user().one("anor/mkr/payment_type_list:table", ["payment_type_id", "code"],
                                       filters=["payment_type_id", "=", identity])
            codes[label] = payment["code"]
        if not codes.get(label):
            raise RetryBlocked(f"Importda {label} kodi tanlangan, QA yozuvida kod bo‘sh")
        fields[label] = codes[label]

    records = [{**fields, DATE: delivery, QUANTITY: quantity}
               for delivery, quantity in zip(delivery_dates, (1, 3), strict=True)]
    return order_import_workbook(columns, start, records)


def _preview(case):
    page, base = case.page, OrderPage(case.page)
    def preview_grid(heading):
        header = page.locator(".smt-grid-header:visible").filter(has=page.get_by_text(heading, exact=True))
        expect(header).to_have_count(1)
        return header.locator("xpath=ancestor::*[self::smt-table or self::smt-data-table][1]")

    grid = preview_grid("ИД заказа")
    rows = grid.locator(".smt-data-row")
    expect(rows).to_have_count(2)
    expect(preview_grid("Ошибка").locator(".smt-data-row")).to_have_count(0)
    headings = grid_labels(grid)
    for label in ("ИД заказа", "Цена", QUANTITY):
        if headings.count(label) != 1:
            raise AssertionError(f"Import natijasida {label} ustuni yagona emas")
    orders = {}
    for row in rows.all():
        base.text(case.client, case.product, case.price_type, "Основной склад", root=row)
        identity = positive_id(base.grid_cell(row, column_index(headings, "ИД заказа"), return_value=True, remove_spaces=True))
        raw_quantity = base.grid_cell(row, column_index(headings, QUANTITY), return_value=True)
        if not raw_quantity.strip():
            raise AssertionError(f"№{identity}: Excel yuklandi, lekin «{QUANTITY}» katagi bo‘sh")
        quantity = parse_amount(raw_quantity)
        price = parse_amount(base.grid_cell(row, column_index(headings, "Цена"), return_value=True))
        case.check("Import qatoridagi narx", 1500, price)
        orders[str(quantity.normalize())] = identity
    case.check("Import qatorlaridagi miqdorlar", ["1", "3"], sorted(orders))
    case.check("Ikki alohida buyurtma IDsi", 2, len(set(orders.values())))
    return orders


def run_order_date_import(case, catalog, directory):
    """Ayni klientga Excelni bir marta saqlab, ikkala IDning sanasi va tovar qatorini qayta ochish."""
    base, page = OrderPage(case.page), case.page
    open_order_list(base, a2=True)
    state = ModuleSetupState(directory / "order-date-import-state.json", dict(case.baseline))
    try:
        api = state.user()
        prior = value("two_date_import_save")
        if prior is None:
            case.check("Importdan avval alohida klientda buyurtma yo‘q", [], client_order_ids(api, case.client_id))
            require_available(case, 4)
            with allure.step("Eski Заказы ro‘yxatidan sanalar bo‘yicha importni ochish"):
                route = open_order_import(base, by_date=True)
                today = base.input(label="Дата доставки по умолчанию", expect_value=re.compile(r"^\d{2}\.\d{2}\.\d{4}$"),
                                   return_value=True)
                dates = [today, base.date(today, days=1)]
                content = _workbook(case, catalog, state, dates)
            with allure.step("Bitta fayldagi 1 va 3 donani ikki yetkazish sanasiga yuklash"):
                allure.attach(content, name="Ikki yetkazish sanasi", extension="xlsx")
                preview_order_import(base, route, "ikki-sana.xlsx", content)
                orders = _preview(case)
                prior = value("two_date_import_save", {"dates": dates, "orders": orders})
                save_order_import(base, route)
        dates, orders = prior["dates"], prior["orders"]
        for quantity, delivery in zip((1, 3), dates, strict=True):
            identity = orders[str(quantity)]
            with allure.step(f"№{identity}: {delivery} uchun {quantity} dona × 1 500 so‘m"):
                open_order_list(base, a2=True)
                rows = client_order_rows(case, base, count=2)
                total = quantity * 1500
                amount_label = re.compile(r"^" + r"\s*".join(str(total)) + r"$")
                row = rows.filter(has=page.get_by_text(amount_label))
                expect(row).to_have_count(1)
                base.text(case.client, delivery, "Черновик", root=row)
                base.click(locator=row.get_by_text(amount_label))
                # The expanded action strip is the selected row's next sibling.
                actions = row.locator("xpath=following-sibling::*[1]")
                base.click(name=ORDER_VIEW_BUTTON_NAME, root=actions)
                base.expect_page(heading="Заказ / Просмотр", url="trade/tdeal/order/order_view")
                for label, expected in (("ИД заказа", identity), ("Статус", "Черновик"), ("Клиент", case.client),
                                        ("Дата заказа", dates[0]), ("Дата отгрузки", delivery)):
                    base.form_view(label=label, expect_value=expected)
                case.remember_order(identity)
                base.form_view(label="Сумма заказа", expect_value=str(total), remove_spaces=True)
                goods = page.locator("smt-table:visible").filter(has=page.get_by_text(case.product, exact=True))
                expect(goods.locator(".smt-data-row")).to_have_count(1)
                check_line(case, case.product, case.price_type, initial_quantity=quantity, quantity=quantity,
                           price=1500, discount=0, net=quantity * 1500)
    finally:
        state.close()
