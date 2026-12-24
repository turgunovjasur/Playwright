"""Admin prepares one ordinary draft in the dedicated 12% VAT branch."""
from contextlib import closing

import allure
from playwright.sync_api import expect

from tests.test_orders.helpers.navigation import open_order_list, OrderPage
from tests.api.core.client import APIError, positive_id
from tests.api.core.state import SetupState
from tests.runners.helpers.retry.checkpoints import value
from tests.runners.helpers.retry.state import stable_uuid
from tests.test_orders.setup_cases.vat_setup import prepare_vat_branch
from tests.test_orders.helpers.flows.order_import import (
    QUANTITY, open_order_import, order_import_columns, order_import_workbook, preview_order_import, save_order_import,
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


@allure.step("«Заказы → Создать → Импорт» orqali 1 dona uchun yangi qoralama saqlash")
def prepare_vat_draft(base, fixture, *, checkpoint="vat_draft_id"):
    page = base.page
    open_order_list(base, a2=True)
    # This fixture needs one draft for today, without the multi-date import permission.
    route = open_order_import(base, by_date=False)
    record = {**fixture["ids"], QUANTITY: 1, "Тип ТМЦ": "G", "Балансовый": "Y"}
    columns, start = order_import_columns(base, record)
    for label in ("Рабочая зона", "Штат", "Клиент", "Склад", "ТМЦ", "Типы оплат"):
        control = page.locator("smt-control").filter(has=page.get_by_text(label, exact=True))
        base.radio(label="По ИД", click=True, root=control)
    content = order_import_workbook(columns, start, [record])
    preview_order_import(base, route, f"{checkpoint}.xlsx", content)
    preview = page.locator(".smt-data-row:visible").filter(has=page.get_by_text(fixture["goods"], exact=True))
    expect(preview).to_have_count(1)
    base.text(fixture["client"], fixture["price_type"], root=preview)
    order_id = positive_id(preview.locator('[data-smt-col-key="deal_id"]').inner_text().strip())
    value(checkpoint, order_id)
    save_order_import(base, route)
    return order_id
