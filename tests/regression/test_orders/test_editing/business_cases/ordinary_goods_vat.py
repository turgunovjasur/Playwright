"""SCN-042. Faqat admin, oddiy tovar va QQS narx ichida bo‘lgan qoralama."""
import json
from decimal import Decimal

import allure
from playwright.sync_api import expect

from tests.api.core.client import positive_id
from tests.regression.helpers.retry.checkpoints import reuse, value, verified
from tests.regression.helpers.retry.reconcile import allow_absent_ui_write, is_retry
from tests.regression.test_orders.helpers.discounts import parse_amount
from tests.regression.test_orders.helpers.flows.order import open_order_summary, reopen_order_goods
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.regression.test_orders.setup_cases.vat_draft import open_vat_branch, prepare_vat_draft


def _read_card(base, order_id, fixture):
    base.navigate_to(tab="Продажа", name="Заказы")
    base.expect_page(heading="Заказы", url="/a2/trade/tdeal/order/order_list")
    base.open_route(f"trade/tdeal/order/order_view?deal_id={positive_id(order_id)}", heading="Заказ / Просмотр")
    for label, expected in (("ИД заказа", order_id), ("Клиент", fixture["client"]),
                            ("Статус", "Черновик"), ("Кем создан", "Admin")):
        base.form_view(label=label, expect_value=expected)
    grid = base.page.locator("smt-table:visible").filter(has=base.page.get_by_text(fixture["goods"], exact=True))
    expect(grid.locator(".smt-data-row")).to_have_count(1)
    row = base.grid(fixture["goods"], fixture["price_type"], root=grid)
    result = {}
    for field in ("initial_quantity", "quantity", "price", "vat_amount", "sold_amount"):
        header = grid.locator(f'.smt-grid-header [data-smt-col-key="{field}"]')
        expect(header).to_have_count(1)
        cell = row.locator(f'[data-smt-col-key="{field}"]')
        expect(cell).to_be_visible()
        result[field] = str(parse_amount(cell.inner_text()))
    result["total"] = str(parse_amount(base.form_view(label="Сумма заказа", return_value=True)))
    return result


def _assert_card(actual, quantity, total, vat):
    expected = dict(initial_quantity=1, quantity=quantity, price=1120, vat_amount=vat, sold_amount=total, total=total)
    assert {key: Decimal(n) for key, n in actual.items()} == expected


def run_ordinary_goods_vat(page, baseline, directory):
    base = OrderPage(page)
    fixture = open_vat_branch(page, baseline, directory)
    order_id = value("vat_draft_id") or prepare_vat_draft(base, fixture)
    evidence = {"filial": fixture["branch"], "login": "admin@" + baseline["company_code"], "order_id": order_id}

    def record(stage, actual):
        evidence[stage] = actual
        detail = json.dumps(evidence, ensure_ascii=False, indent=2)
        (directory / "vat-result.json").write_text(detail + "\n", encoding="utf-8")
        allure.attach(detail, name=stage, attachment_type=allure.attachment_type.JSON)

    with allure.step(f"№{order_id} · 1 dona, jami 1 120 so‘m, QQS 120 so‘m"):
        first = _read_card(base, order_id, fixture)
        if not (is_retry() and parse_amount(first["quantity"]) == 2 and reuse("vat_one_piece")):
            record("before", first)
            _assert_card(first, 1, 1120, 120)
            verified("vat_one_piece")
            with allure.step("Eski «Редактировать»da faqat miqdorni 2 qilish va saqlash"):
                reopen_order_goods(page)
                base.input(label="Кол-во", expect_value="1")
                base.input(label="Кол-во", value="2", press_tab=True)
                open_order_summary(page, expected_total=2240)
                if is_retry():
                    allow_absent_ui_write("anor/mdeal/order/order+edit$save", identity={"deal_id": order_id})
                base.click(name="Сохранить", exact=True)
                base.confirm_biruni("Сохранить?")
                base.expect_page(heading="Заказ / Просмотр", url="order_view")
                base.form_view(label="ИД заказа", expect_value=order_id)
    with allure.step(f"Eski «Заказы» ro‘yxatidan yana №{order_id} kartasini ochish"):
        final = _read_card(base, order_id, fixture)
        record("reopened", final)
        _assert_card(final, 2, 2240, 240)
