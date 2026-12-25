"""Shared order workbook mapping, upload and UI confirmation."""
from io import BytesIO
import re
from urllib.parse import urlsplit

from openpyxl import Workbook
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import expect

from tests.runners.helpers.retry.state import RetryBlocked
from tests.shared.order_import import DATED_IMPORT, DATED_IMPORT_TITLE
from utils.base_pages import UI_TIMEOUT_MS
from utils.report_safety import safe_text


ORDER_IMPORT = "anor/mdeal/order/import"
QUANTITY = "Количество заказа"


def open_order_import(base, *, by_date):
    if by_date:
        base.action("Импорт по датам", menu="Создать")
        base.expect_page(heading=DATED_IMPORT_TITLE, url="/a2/" + DATED_IMPORT)
    else:
        base.action("Импорт", menu="Создать")
        base.expect_page(heading="Заказ (импорт)", url=ORDER_IMPORT)
    base.ui_select(label="Статус", expect_value="Черновик")
    return DATED_IMPORT if by_date else ORDER_IMPORT


def order_import_columns(base, fields, *, optional=()):
    page = base.page
    rows = page.locator(".smt-data-row:visible")
    # A new API-setup operator has no saved Excel mapping. Reserve every
    # configured column, including optional fields outside this workbook.
    assigned = rows.locator('[data-smt-col-key="column_number"] input').evaluate_all(
        "inputs => inputs.map(input => input.value)"
    )
    used = {int(raw) for raw in assigned if raw.isdecimal()}
    free = (n for n in range(1, 16385) if n not in used)
    columns = {}
    for label in fields:
        name_cell = page.locator('[data-smt-col-key="name"]').filter(
            has_text=re.compile(r"^\s*" + re.escape(label) + r"\s*\*?\s*(?:Заполнение.*)?\s*$")
        )
        editor = rows.filter(has=name_cell).locator('[data-smt-col-key="column_number"] input')
        expect(editor).to_have_count(1)
        raw = editor.input_value()
        if label in optional and not raw:
            continue
        if not raw:
            number = next(free, None)
            if number is None:
                raise RetryBlocked("Excel importi uchun bo‘sh ustun qolmagan")
            raw = str(number)
            base.input(locator=editor, value=raw, press_tab=True)
            expect(editor).to_have_value(raw)
        if not raw.isdecimal() or not 1 <= int(raw) <= 16384 or int(raw) in columns.values():
            raise RetryBlocked(f"Import ustuni tanlanmagan yoki takrorlangan: {label} = {raw!r}")
        columns[label] = int(raw)
    start = int(base.input(label="Начальная строка", return_value=True))
    return columns, start


def order_import_workbook(columns, start, records):
    if start < 1 or start + len(records) - 1 > 1048576:
        raise RetryBlocked("Excel importi uchun boshlang‘ich satr yaroqsiz")
    book = Workbook()
    try:
        sheet = book.active
        if start > 1:
            for label, column in columns.items():
                sheet.cell(start - 1, column, label)
        for index, record in enumerate(records):
            for label, item in record.items():
                sheet.cell(start + index, columns[label], item)
        buffer = BytesIO()
        book.save(buffer)
        return buffer.getvalue()
    finally:
        book.close()


def preview_order_import(base, route, filename, content):
    page = base.page
    page.locator('main input[type="file"]').set_input_files({
        "name": filename, "mimeType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "buffer": content,
    })
    if route == DATED_IMPORT:
        expect(page.get_by_role("button", name="Удалить файл", exact=True)).to_be_visible()
    _submit(base, route, "Загрузить файл" if route == DATED_IMPORT else "Импорт", "import_file")


def save_order_import(base, route):
    _submit(base, route, "Сохранить", "save")


def _submit(base, route, button, action):
    page = base.page

    def received(response):
        return (response.request.method == "POST" and
                urlsplit(response.url).path.endswith("/" + route + ":" + action))

    with page.expect_response(received, timeout=UI_TIMEOUT_MS) as pending:
        base.click(name=button, exact=True)
        confirm = page.get_by_role("dialog").get_by_role("button", name=re.compile("^да$", re.I))
        error = page.get_by_role("dialog").filter(has=page.get_by_role("heading", name="Ошибка", exact=True))
        while not pending.is_done():
            try:
                confirm.or_(error).first.wait_for(state="visible", timeout=250)
            except PlaywrightTimeoutError:
                continue
            if error.is_visible():
                raise AssertionError(f"{button}: {error.inner_text()}")
            base.confirm_biruni()
            break
    response = pending.value
    if not response.ok:
        raise AssertionError(f"{button}: HTTP {response.status}")
    response.finished()
    if action == "import_file":
        # A rejected workbook still returns HTTP 200 with no preview rows.
        preview = response.json()
        if isinstance(preview, dict) and preview.get("errors"):
            error = preview["errors"][0]
            details = safe_text(error.get("items", []))[:500]
            raise AssertionError(f"Excel importi, {error.get('row_id', '?')}-qator: {details}")
