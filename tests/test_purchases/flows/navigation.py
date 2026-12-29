"""Navigation between purchase lists and their related forms."""
import re


def next_purchase_step(base, step):
    """Use the forward action, excluding numbered progress buttons with the same aria-label."""
    caption = r"Доп(?:\.|олнительные) расходы" if step == "Дополнительные расходы" else re.escape(step)
    label = re.compile(rf"^\s*(?:Далее|{caption})\s*$")
    base.click(locator=base.page.get_by_role("button").filter(has_text=label))


def open_purchases(base):
    base.navigate_to(tab="Склад", name="Закупки")
    base.expect_page(heading="Закупки", url="purchase_list")


def open_receipts(base):
    base.navigate_to(tab="Склад", name="Поступления ТМЦ на склад")
    base.expect_page(heading="Поступления ТМЦ на склад", url="input_list")


def open_purchase_writeoffs(base):
    base.click(role="link", name="Списания при закупке", exact=True)
    base.expect_page(heading="Списания при закупке", url="purchase_writeoff_list")
