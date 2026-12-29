"""Shared goods entry, promotion selection checks and totals for a bonus draft."""
import re


from tests.test_orders.helpers.flows.order import (
    expect_selected_promotions,
    check_saved_total,
    open_promotions_tab,
    promotion_card,
    fill_order_reference,
)
from tests.test_orders.helpers.flows.order_lines import check_paid_line


def _check_amount(case, base, label, expected, caption):
    base.input(label=label, expect_value=expected)
    actual = base.input(label=label, return_value=True)
    case.check(caption, expected, re.sub(r"\s+", "", actual))


def check_bonus_summary(case, base, *, selected, total, reopened):
    expect_selected_promotions(case.page, selected)
    base.click(name="Далее", exact=True)
    stage = "Qayta ochilgan" if reopened else "Saqlashdan oldingi"
    _check_amount(case, base, "ИТОГО", total, f"{stage} order jami (so'm)")


def fill_bonus_draft(case, base, *, discount, caption):
    _check_amount(case, base, "Сумма скидки/наценки", discount, caption)
    fill_order_reference(base, case.reference, "Черновик")


def check_bonus_order(
    case, base, *, total, quantity, price, total_caption, order_caption="Saqlangan order jami (so'm)",
):
    check_saved_total(case, base, total, order_caption)
    check_paid_line(case, base, quantity=quantity, price=price, total=int(total), total_caption=total_caption)
    base.tab(name="Акция")


def bonus_switch(case, base, *, quantity):
    open_promotions_tab(base)
    card = promotion_card(case.page, case.promotions["bonus"]["name"])
    base.grid(case.bonus_product, str(quantity), root=card)
    return card.get_by_role("switch")
