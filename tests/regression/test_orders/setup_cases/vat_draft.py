"""Admin prepares one ordinary draft in the dedicated 12% VAT branch."""
import os
import re

import allure
from playwright.sync_api import expect

from tests.api.client import positive_id
from tests.api.state import SetupState
from tests.regression.helpers.retry.checkpoints import value
from tests.regression.test_orders.helpers.discounts import parse_amount
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.regression.test_orders.test_imports.business_cases.order_date_import import (
    DATE, FIELDS, QUANTITY, order_import_workbook, submit_order_import,
)
from tests.shared.authorization import dashboard, login


@allure.step("QQS 12% bo‘lgan QA filialini admin sifatida ochish")
def open_vat_branch(page, baseline, directory, *, exchange=False):
    fixture = vat_fixture(baseline, directory, exchange=exchange)
    branch = fixture["branch"]
    login(page, email="admin@" + baseline["company_code"], profile="admin")
    dashboard(page)
    base = OrderPage(page)
    if not page.get_by_role("button", name="SFA " + branch, exact=True).is_visible():
        base.switch_filial(name=branch)
    expect(page.get_by_role("button", name="SFA " + branch, exact=True)).to_be_visible()
    return fixture


def vat_fixture(baseline, directory, *, exchange=False):
    """Read the isolated VAT branch data without changing the UI login."""
    branch = os.getenv("ORDER_VAT_BRANCH", "QA-Order-MIG-0412")
    prefix = os.getenv("ORDER_VAT_FIXTURE_CODE", "QAOM0412")
    state = SetupState(directory / "vat-branch.json", dict(baseline))
    try:
        head = state.admin(head_filial=True)
        branch_id = head.one("anor/mr/filial_list:table", ["filial_id"], filters=["name", "=", branch])["filial_id"]
        view = head.model("anor/mr/filial_view", filial_id=branch_id)
        assert parse_amount(str(view["filial_vat_percent"])) == 12, f"{branch}: QQS 12% bo‘lishi kerak"
        api = head.use_filial(branch_id)
        ids, names = {}, {}
        for key, label, route, column, suffix in (
            ("room", "Рабочая зона", "anor/mrf/room_list", "room_id", "room"),
            ("staff", "Штат", "anor/mrf/robot_list", "robot_id", "staff"),
            ("client", "Клиент", "anor/mr/person/natural_person_list", "person_id", "client"),
            ("price_type", "ИД типа цены", "anor/mkr/price_type_list", "price_type_id", "price"),
            ("goods", "ТМЦ", "anor/mr/product/inventory_list", "product_id", "Base"),
        ):
            item = api.one(route + ":table", [column, "name"], filters=["code", "=", prefix + "-" + suffix])
            ids[label], names[key] = int(item[column]), item["name"]
        for label, route, column, name in (
            ("Тип оплаты", "anor/mkr/payment_type_list", "payment_type_id", "Наличные деньги"),
            ("Склад", "anor/mkw/warehouse_list", "warehouse_id", "Основной склад"),
        ):
            ids[label] = int(api.one(route + ":table", [column], filters=["name", "=", name])[column])
        if exchange:
            names["swap"] = api.one("anor/mr/product/inventory_list:table", ["name"],
                                    filters=["code", "=", prefix + "-Swap"])["name"]
            attached = api.table("anor/mrf/room_attachment:table_warehouse", ["warehouse_id", "name"],
                                 data={"room_id": ids["Рабочая зона"], "attached": "Y"})
            names["return_warehouse"] = next((item["name"] for item in attached
                                              if int(item["warehouse_id"]) != ids["Склад"]), None)
    finally:
        state.close()
    return {"branch": branch, "ids": ids, **names}


@allure.step("Eski «Заказы → Создать → Импорт по датам» orqali 1 dona uchun yangi qoralama saqlash")
def prepare_vat_draft(base, fixture, *, checkpoint="vat_draft_id"):
    page = base.page
    base.navigate_to(tab="Продажа", name="Заказы")
    base.expect_page(heading="Заказы", url="/a2/trade/tdeal/order/order_list")
    base.action("Импорт по датам", menu="Создать")
    base.expect_page(heading="Заказ / Импорт", url="trade/tdeal/order/import_many")
    base.ui_select(label="Статус", expect_value="Черновик")
    columns = {label: index for index, label in enumerate((*FIELDS, "Тип оплаты"), start=1)}
    rows = page.locator(".smt-data-row:visible")
    for label, number in columns.items():
        name = re.compile(r"^\s*" + re.escape(label) + r"\s*\*?\s*(?:Заполнение.*)?\s*$")
        row = rows.filter(has=page.locator('[data-smt-col-key="name"]').filter(has_text=name))
        editor = row.locator('[data-smt-col-key="column_number"] input')
        editor.fill(str(number))
        editor.press("Tab")
    for label in ("Рабочая зона", "Штат", "Клиент", "Склад", "ТМЦ", "Тип оплаты"):
        control = page.locator("smt-control").filter(has=page.get_by_text(label, exact=True))
        control.locator('input[type="radio"][value="id"]').check(force=True)
    day = base.input(label="Дата доставки по умолчанию", return_value=True)
    start = int(base.input(label="Начальная строка", return_value=True))
    record = {**fixture["ids"], QUANTITY: 1, "Тип ТМЦ": "G", "Балансовый": "Y",
              "Дата и время заказа": day + " 11:30:00", DATE: day}
    page.locator('main input[type="file"]').set_input_files({
        "name": f"{checkpoint}.xlsx", "mimeType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "buffer": order_import_workbook(columns, start, [record]),
    })
    submit_order_import(base, "Загрузить файл", "import_file")
    preview = page.locator(".smt-data-row:visible").filter(has=page.get_by_text(fixture["goods"], exact=True))
    expect(preview).to_have_count(1)
    base.text(fixture["client"], fixture["price_type"], root=preview)
    order_id = positive_id(preview.locator('[data-smt-col-key="deal_id"]').inner_text().strip())
    value(checkpoint, order_id)
    submit_order_import(base, "Сохранить", "save")
    return order_id
