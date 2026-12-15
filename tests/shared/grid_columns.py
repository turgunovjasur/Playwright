from playwright.sync_api import expect

from utils.base_pages.auto_base_page import AutoBasePage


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
    headers = grid.locator(".smt-grid-header").first.locator(":scope > div[data-smt-col-key]")

    def labels():
        return [" ".join(label.split()) for label in headers.all_text_contents()]

    for label in fields.values():
        if label != search_name and label not in labels():
            base.grid_setting(menu_name="Настройка таблицы", field_name=label)
    if search_name is not None:
        base.grid_setting(menu_name="Настройка таблицы", field_name=search_name, search_name=search_name)
    current = labels()
    result = {}
    for key, label in fields.items():
        if current.count(label) != 1:
            raise AssertionError(f"Ustun yagona emas yoki topilmadi: {label}; headers={current}")
        result[key] = current.index(label)
    return result
