"""Shared editable and read-only Smartup grid headers."""


def grid_headers(grid):
    return grid.locator(".smt-grid-header [data-smt-col-key]")


def first_header_cells(grid, *, visible=False):
    selector = ".smt-grid-header:visible" if visible else ".smt-grid-header"
    return grid.locator(selector).first.locator(":scope > div[data-smt-col-key]")
