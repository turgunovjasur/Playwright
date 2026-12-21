"""Eski Заказы kartasida almashuvning ikki tomoni va qaytarim ombori."""
import json
import re
from contextlib import nullcontext
from urllib.parse import unquote, urlsplit

import allure
from playwright.sync_api import expect

from tests.api.core.client import positive_id
from tests.regression.helpers.retry.checkpoints import reuse, value, verified
from tests.regression.helpers.retry.reconcile import allow_absent_ui_write, is_retry
from tests.regression.test_orders.helpers.discounts import parse_amount
from tests.regression.test_orders.helpers.flows.order import open_order_summary, reopen_order_goods
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.regression.test_orders.setup_cases.vat_draft import open_vat_branch, prepare_vat_draft
from tests.shared.navigation import open_form_from_list
from utils.base_pages import UI_TIMEOUT_MS


def _return_warehouse(base, fixture):
    if fixture["return_warehouse"]:
        return fixture["return_warehouse"]
    name = fixture["return_name"]
    if is_retry():
        allow_absent_ui_write("anor/mkw/warehouse+add$save", identity={"name": name})
    base.navigate_to(tab="Склад", name="Склады")
    base.expect_page(heading="Склады", url="warehouse_list")
    open_form_from_list(base.page, heading="Склад (создание)", url="warehouse")
    base.input(label="Название", value=name)
    base.input(label="Код", value=name)
    base.b_input(label="Тип склада", value="Minor")
    base.multiselect(label="Рабочие зоны", value=fixture["room"])
    base.click(name="Сохранить", exact=True)
    base.expect_page(heading="Склады", url="warehouse_list")
    return name


def _submit(base, order_id):
    open_order_summary(base.page)
    if is_retry():
        allow_absent_ui_write("anor/mdeal/order/order+edit$save", identity={"deal_id": order_id})
    base.click(name="Сохранить", exact=True)
    base.confirm_biruni("Сохранить?")


def _same_order(base, order_id):
    base.expect_page(heading="Заказ / Просмотр", url="order_view")
    base.form_view(label="ИД заказа", expect_value=order_id)


def _saved_return(response, order_id):
    """The card omits the return field until the first exchange is saved."""
    if not response.ok:
        raise AssertionError(f"Buyurtma kartasini ochish HTTP {response.status}")
    model = response.json()
    if isinstance(model, list) and len(model) >= 3 and model[0] == "(^_^)":
        model = model[2]
    if not isinstance(model, dict) or str(model.get("deal_id")) != str(order_id) or model.get("status") != "D":
        raise AssertionError("Qayta urinishda aynan shu buyurtma qoralamasi kutilgan edi")
    amount = parse_amount(str(model["exchange_return_amount"]))
    returns = model["exchange_returns"]
    if amount not in (0, 1120, 2240) or not isinstance(returns, list) or bool(returns) != bool(amount):
        raise AssertionError(f"№{order_id}: qaytarim summasi yoki almashuv qatorlari mos emas ({amount})")
    return amount


def _exchange_card(base, product, quantity, warehouse):
    for label, amount in (("Сумма заказа", 1120 * (1 + quantity)), ("Сумма возврата", 1120 * quantity),
                          ("Итого к оплате", 1120)):
        actual = parse_amount(base.form_view(label=label, return_value=True))
        assert actual == amount, f"{label}: {actual} (kutilgan {amount})"
    base.tab(name="Обмен")
    grids = base.page.locator("smt-table:visible").filter(has=base.page.get_by_text(product, exact=True))
    expect(grids).to_have_count(2)
    for grid in (grids.first, grids.last):
        row = grid.locator(".smt-data-row").filter(has=base.page.get_by_text(product, exact=True))
        for key, amount in (("quantity", quantity), ("price", 1120), ("sold_amount", 1120 * quantity)):
            cell = row.locator(f'[data-smt-col-key="{key}"]')
            cell.scroll_into_view_if_needed()
            expect(cell).to_have_text(re.compile(r"\s*".join(str(amount)) + r"(?:[.,]0+)?"), use_inner_text=True)
            assert parse_amount(cell.inner_text()) == amount
    base.text("Основной склад", root=grids.first)
    base.text(warehouse, root=grids.last)


def run_exchange_warehouse(page, baseline, directory):
    base = OrderPage(page)
    fixture = open_vat_branch(page, baseline, directory, exchange=True)
    warehouse = _return_warehouse(base, fixture)
    order_id = value("exchange_draft_id") or prepare_vat_draft(base, fixture, checkpoint="exchange_draft_id")
    route = f"trade/tdeal/order/order_view?deal_id={positive_id(order_id)}"
    result = {"order_id": order_id, "branch": fixture["branch"], "return_warehouse": warehouse, "passed": []}

    def record():
        (directory / "exchange-result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                                                        encoding="utf-8")

    def order_view(response):
        return (response.request.method == "POST"
                and unquote(urlsplit(response.url).path).endswith("/trade/tdeal/order/order_view:model"))

    record()
    pending = page.expect_response(order_view, timeout=UI_TIMEOUT_MS) if is_retry() else nullcontext()
    with pending as loaded:
        base.open_route(route, heading="Заказ / Просмотр")
    base.form_view(label="ИД заказа", expect_value=order_id)
    base.form_view(label="Клиент", expect_value=fixture["client"])
    saved_return = _saved_return(loaded.value, order_id) if loaded is not None else 0
    if loaded is not None and saved_return == 0:
        base.form_view(label="Сумма заказа", expect_value=re.compile(r"^1\s*120(?:[.,]0+)?$"))
    for quantity in (1, 2):
        checkpoint = f"exchange_view_{quantity}"
        if saved_return > 1120 * quantity:
            assert reuse(checkpoint), "Keyingi miqdor saqlangan, lekin oldingi qiymat tekshirilmagan"
            continue
        if saved_return == 1120 * quantity:
            _exchange_card(base, fixture["swap"], quantity, warehouse)
            verified(checkpoint)
            continue
        with allure.step(f"Almashuvda {quantity} dona. Saqlash va kartaning ikkala jadvalini tekshirish"):
            reopen_order_goods(page)
            base.tab(name="Обмен")
            base.b_input(label="Склад для возврата", value=warehouse)
            grid = page.locator("smt-table:visible").first
            row = grid.locator(".smt-data-row").first
            if quantity == 1:
                base.b_input(placeholder="Выберите...", root=row, value=fixture["swap"], exact=False)
                base.input(locator=row.locator('[data-smt-col-key="price"] input'), value="1120", press_tab=True)
            else:
                base.b_input(placeholder="Выберите...", root=row, expect_value=fixture["swap"])
            base.input(locator=row.locator('[data-smt-col-key="quantity"] input'), value=str(quantity), press_tab=True)
            _submit(base, order_id)
            _same_order(base, order_id)
            _exchange_card(base, fixture["swap"], quantity, warehouse)
            verified(checkpoint)
            result["passed"].append(f"view-quantity-{quantity}")
            record()
    with allure.step("Qayta tahrirda omborsiz saqlash rad etilishini tekshirish"):
        reopen_order_goods(page)
        base.tab(name="Обмен")
        base.b_input(label="Склад для возврата", expect_value="")
        _submit(base, order_id)
        base.close_biruni_alert("Есть товары для обмена, но не выбран склад для возврата")
        result["passed"].append("warehouse-required")
        record()
    with allure.step("Omborni qayta tanlab, shu buyurtmani saqlash"):
        base.click(name="Назад", exact=True)
        base.tab(name="Обмен")
        base.b_input(label="Склад для возврата", value=warehouse)
        _submit(base, order_id)
        _same_order(base, order_id)
        _exchange_card(base, fixture["swap"], 2, warehouse)
        result["passed"].append("saved-with-reselected-warehouse")
        record()
