"""Shared editable and read-only Smartup grid headers."""


def grid_headers(grid):
    return grid.locator(".smt-grid-header [data-smt-col-key]")
