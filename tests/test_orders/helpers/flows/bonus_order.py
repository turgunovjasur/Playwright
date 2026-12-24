"""Shared goods entry, promotion selection checks and totals for a bonus draft."""
import re

import allure
from playwright.sync_api import expect

from tests.test_orders.helpers.flows.order import open_promotions_tab, promotion_card
from tests.runners.helpers.preparation.stock_guard import require_available
from tests.test_orders.helpers.flows.order import (
    fill_order_reference,
    open_new_order,
    select_client_product,
)
from tests.test_orders.helpers.flows.order_lines import check_paid_line


def start_bonus_order(case, base, *, quantity, bonus_quantity, caption, **selection):
    require_available(case, quantity, bonus_quantity=bonus_quantity)
    open_new_order(case.page)
    with allure.step(caption):
        select_client_product(case.page, case.client, case.product, case.price_type, **selection)
        base.input(label="Кол-во", value=str(quantity), press_tab=True)


def _check_amount(case, base, label, expected, caption):
    base.input(label=label, expect_value=expected)
    actual = base.input(label=label, return_value=True)
    case.check(caption, expected, re.sub(r"\s+", "", actual))


def check_bonus_summary(case, base, *, selected, total, reopened):
    expect(case.page.locator("article [role='switch'][aria-checked='true']")).to_have_count(selected)
    base.click(name="Далее", exact=True)
    stage = "Qayta ochilgan" if reopened else "Saqlashdan oldingi"
    _check_amount(case, base, "ИТОГО", total, f"{stage} order jami (so'm)")


def fill_bonus_draft(case, base, *, discount, caption):
    _check_amount(case, base, "Сумма скидки/наценки", discount, caption)
    fill_order_reference(base, case.reference, "Черновик")


def check_bonus_order(case, base, *, total, quantity, price, total_caption):
    base.form_view(label="Сумма заказа", expect_value=total, remove_spaces=True)
    actual = base.form_view(label="Сумма заказа", return_value=True, remove_spaces=True)
    case.check("Saqlangan order jami (so'm)", total, actual)
    check_paid_line(case, base, quantity=quantity, price=price, total=int(total), total_caption=total_caption)
    base.tab(name="Акция")


def bonus_switch(case, base, *, quantity):
    open_promotions_tab(base)
    card = promotion_card(case.page, case.promotions["bonus"]["name"])
    base.grid(case.bonus_product, str(quantity), root=card)
    return card.get_by_role("switch")
