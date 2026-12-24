from playwright.sync_api import expect

from utils.base_pages.grid_headers import first_header_cells
from utils.base_pages.grid_headers import grid_headers
from utils.base_pages.auto_base_page import AutoBasePage


def header_labels(headers):
    return [" ".join(label.split()) for label in headers.all_text_contents()]


def grid_labels(grid):
    """Read the selected grid without changing its layout or active search."""
    return header_labels(grid_headers(grid))


def column_index(labels, label):
    if labels.count(label) != 1:
        raise AssertionError(f"Ustun yagona emas yoki topilmadi: {label}; headers={labels}")
    return labels.index(label)


def grid_columns(page, fields, *, search_name=None):
    """Joriy headerlardan indeks oladi; faqat yetishmagan ustunni yoqadi.

    A2 header DOMi AngularBasePage.grid_setting bilan bir xil. Indekslar
    cache qilinmaydi: sozlamadan keyin barcha indekslar qayta o'qiladi.
    So‘ralgan qidiruv maydoni joriy jadvalda yoqiladi.
    """
    base = AutoBasePage(page)
    grid = page.locator("smt-data-table:visible").first
    expect(grid).to_be_visible()
    base.wait_for_loader()
    headers = first_header_cells(grid)

    for label in fields.values():
        if label != search_name and label not in header_labels(headers):
            base.grid_setting(menu_name="Настройка таблицы", field_name=label)
    if search_name is not None:
        base.grid_setting(menu_name="Настройка таблицы", field_name=search_name, search_name=search_name)
    current = header_labels(headers)
    return {key: column_index(current, label) for key, label in fields.items()}


def require_single_page(base, *, limit):
    page = base.page
    if page.get_by_role("button", name="Next pages", exact=True).is_enabled():
        base.grid_controller(expand=str(limit))
    expect(page.get_by_role("button", name="Next pages", exact=True)).to_be_disabled()
    expect(page.get_by_role("button", name="Previous pages", exact=True)).to_be_disabled()
