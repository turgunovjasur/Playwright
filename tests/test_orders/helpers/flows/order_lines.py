"""Checks shared by order, return, limit and promotion scenarios."""
import re

from playwright.sync_api import expect

from tests.shared.grid_columns import column_index, grid_labels


def single_order_line(base, *values):
    grid = base.page.locator("smt-table:visible").last
    expect(grid.locator(".smt-data-row")).to_have_count(1)
    return base.grid(*values, root=grid), grid_labels(grid)


def _check_cell(case, base, row, labels, label, caption, value, pattern):
    index = column_index(labels, label)
    expect(base.grid_cell(row, index)).to_have_text(pattern)
    actual = base.grid_cell(row, index, return_value=True, remove_spaces=True)
    case.check(caption, value, actual)


def check_paid_line(case, base, *, quantity, price, total, total_caption):
    row, labels = single_order_line(base, case.product)
    for label, caption, value in (
        ("Количество заказа", "Mahsulot miqdori (dona)", str(quantity)),
        ("Цена", "Mahsulot narxi (so'm)", str(price)),
        ("Итого", total_caption, str(total)),
    ):
        # UI groups thousands with a space or a non-breaking space.
        formatted = f"{int(value):,}".replace(",", r"\s*")
        pattern = re.compile(r"^\s*" + formatted + r"\s*$")
        _check_cell(case, base, row, labels, label, caption, value, pattern)


def check_free_line(case, base, *values, quantity):
    row, labels = single_order_line(base, *values)
    for label, caption, value in (
        ("Количество продажи", "Bonus miqdori (dona)", str(quantity)),
        ("Цена", "Bonus narxi (so'm)", "0"),
        ("Итого", "Bonus summasi (so'm)", "0"),
    ):
        _check_cell(case, base, row, labels, label, caption, value, value)


def expect_no_bonus_tab(case, page, caption):
    tab = page.get_by_role("tab", name="Акция", exact=True)
    expect(tab).to_have_count(0)
    case.check(caption, 0, tab.count())
