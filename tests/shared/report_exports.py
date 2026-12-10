"""Rows from Smartup reports opened through the web menu."""
from openpyxl import load_workbook

from utils.base_pages.auto_base_page import AutoBasePage


def export_rows(page, button):
    base = AutoBasePage(page)
    with page.expect_download(timeout=60000) as download:
        base.click(name=button, exact=True)
    with download.value.path().open("rb") as stream:
        workbook = load_workbook(stream, read_only=True, data_only=True)
        try:
            return list(workbook.active.values)
        finally:
            workbook.close()


def records(rows, fields):
    for index, row in enumerate(rows):
        if all(field in row for field in fields):
            return [dict(zip(row, data)) for data in rows[index + 1:]]
    raise AssertionError(f"Excel hisobotida kerakli ustunlar topilmadi: {fields}")


def dimension(base, field, kind="Строка"):
    base.click(name=field, exact=True)
    base.click(locator=base.page.get_by_text(kind, exact=True).filter(visible=True))
    base.click(name=field, exact=True)
