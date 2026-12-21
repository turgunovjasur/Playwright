"""Admin prepares one ordinary draft in the dedicated 12% VAT branch."""
import re
from contextlib import closing

import allure
from playwright.sync_api import expect

from tests.api.core.client import APIError, positive_id
from tests.api.core.state import SetupState
from tests.regression.helpers.retry.checkpoints import value
from tests.regression.helpers.retry.state import stable_uuid
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.regression.test_orders.setup_cases.vat_setup import prepare_vat_branch
from tests.regression.test_orders.test_imports.business_cases.order_date_import import (
    DATE, FIELDS, QUANTITY, order_import_workbook, submit_order_import,
)
from tests.shared.authorization import dashboard, login


@allure.step("QQS 12% bo‘lgan QA filialini admin sifatida ochish")
def open_vat_branch(page, baseline, directory, *, exchange=False):
    code = value("vat_fixture_code")
    if not code:
        if value("exchange_draft_id" if exchange else "vat_draft_id"):
            raise APIError("Eski qoralamaning test filiali noma’lum. Uni yangi filialda ishlatib bo‘lmaydi")
        code = "v" + stable_uuid("vat_branch").hex[:11]
        value("vat_fixture_code", code)
    branch = "QA-VAT-" + code
    # Use the configured company, never another test's filial, room or product IDs.
    local = dict(url=baseline["url"], company_code=baseline["company_code"], code=code, branch=branch)
    with closing(SetupState(directory / "vat-branch.json", local)) as state:
        fixture = prepare_vat_branch(state, baseline, exchange=exchange)
    login(page, email="admin@" + baseline["company_code"], profile="admin")
    dashboard(page)
    base = OrderPage(page)
    if not page.get_by_role("button", name="SFA " + branch, exact=True).is_visible():
        base.switch_filial(name=branch)
    expect(page.get_by_role("button", name="SFA " + branch, exact=True)).to_be_visible()
    return fixture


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
