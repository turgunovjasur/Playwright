"""Buyurtma importi uchun Excel sozlamalari, qatorlar va mijoz buyurtmalari."""
from contextlib import contextmanager
from io import BytesIO
import re

import allure
from openpyxl import Workbook
from playwright.sync_api import expect

from tests.api.core.client import positive_id
from tests.runners.helpers.retry.reconcile import allow_absent_ui_write, is_retry
from tests.test_orders.helpers.navigation import OrderPage


# Ordered headings in the Order goods importer's mapping table.
COLUMNS = (
    "Код", "Балансовый", "Серийный номер", "Номер карточки", "Срок годности",
    "Кол-во", "Тип скидки/наценки", "Процент скидки/наценки",
)
IDENTIFIERS = {"PC": "Код продукции", "PPC": "Код на продукцию", "PI": "ИД продукции"}
WORKBOOK_MAPPING = {
    "starting": "1", "ending": "", "identify": "PC",
    "columns": {label: str(number) for number, label in enumerate(COLUMNS, 1)},
}


def client_order_ids(api, client_id):
    rows = api.table("trade/tdeal/order/order_list:table", ["deal_id", "person_id"],
                     filters=["person_id", "=", client_id])
    if any(str(row["person_id"]) != client_id for row in rows):
        raise AssertionError("Buyurtmalar ro‘yxatida klient filtri boshqa klientni ham qaytardi")
    return sorted(positive_id(row["deal_id"]) for row in rows)


def _column_field(page, modal, label):
    row = modal.locator("smt-table-row").filter(has=page.get_by_text(label, exact=True))
    return row.locator('[data-smt-col-key="column_number"] input')


def _read_mapping(page, base, modal):
    selected = modal.locator('input[type="radio"]:checked')
    expect(selected).to_have_count(1)
    identify = selected.input_value()
    if identify not in IDENTIFIERS:
        raise ValueError(f"Noma’lum import identifikatori: {identify}")
    labels = modal.locator('smt-table-row [data-smt-col-key="name"]')
    expect(labels).to_have_count(len(COLUMNS))
    return {
        "starting": base.input(label="Начальная строка", root=modal, return_value=True),
        "ending": base.input(label="Конечная строка", root=modal, return_value=True),
        "identify": identify,
        "columns": {label: _column_field(page, modal, label).input_value() for label in COLUMNS},
    }


def _write_mapping(page, base, modal, mapping, order_id):
    base.input(label="Начальная строка", value=mapping["starting"], root=modal, press_tab=True)
    base.input(label="Конечная строка", value=mapping["ending"], root=modal, press_tab=True)
    base.radio(IDENTIFIERS[mapping["identify"]], click=True, root=modal)
    for label, value in mapping["columns"].items():
        base.input(locator=_column_field(page, modal, label), value=value, press_tab=True)
    if is_retry():
        identity = {"identify_product_by": mapping["identify"], "starting_row": mapping["starting"]}
        if order_id is not None:
            identity["deal_id"] = order_id
        allow_absent_ui_write("anor/mdeal/order/order_import$save_setting", identity=identity)
    base.click(name="Сохранить", exact=True, root=modal)
    expect(modal.get_by_role("button", name="Загрузить файл", exact=True)).to_be_visible()


def _workbook(product_code, quantity):
    workbook = Workbook()
    try:
        workbook.active.append([product_code, "N", None, None, None, quantity])
        buffer = BytesIO()
        workbook.save(buffer)
        return buffer.getvalue()
    finally:
        workbook.close()


@contextmanager
def goods_import_settings(case, mapping, *, order_id=None, price_type=None):
    """Yield the preview with the requested mapping and always restore user settings."""
    page = case.page
    base = OrderPage(page)
    with allure.step("2 - Заказ (импорт ТМЦ) oynasida ombor va narx turini tanlash"):
        base.click(name="Импорт", exact=True)
        heading = page.get_by_role("heading", name="Заказ (импорт ТМЦ)", exact=True)
        expect(heading).to_be_visible()
        modal = page.locator("main:visible").filter(has=page.get_by_role("tab", name="Настройки", exact=True))
        expect(modal).to_have_count(1)
        base.b_input(label="Склад", value="Основной склад", clear=True, root=modal)
        base.b_input(label="Тип цены", value=price_type or case.price_type, clear=True, root=modal)
    with allure.step("3 - Joriy foydalanuvchining import sozlamalarini qayd etish"):
        base.tab(name="Настройки", root=modal)
        current = _read_mapping(page, base, modal)
        original = case.workflow.setdefault("original_import_mapping", current)
        case.checkpoint()
        if current not in (original, mapping):
            raise AssertionError("Import sozlamalari boshqa sessiyada o‘zgargan")
    try:
        if current != mapping:
            _write_mapping(page, base, modal, mapping, order_id)
        else:
            base.click(name="Назад", exact=True, root=modal)
        yield modal
    except Exception:
        # A parse failure can leave its error or confirmation over the Settings tab.
        dialogs = page.get_by_role("dialog").filter(visible=True)
        if dialogs.filter(has_text=re.compile(r"ошибка|error|URL\s*:|Uri\s*:", re.I)).count():
            base.close_biruni_alert()
        elif dialogs.filter(has_text="Загрузить выбранный файл?").count():
            base.confirm_biruni("Загрузить выбранный файл?", button_name="нет")
        raise
    finally:
        if original != mapping:
            with allure.step("5 - Tahlil natijasidan qat’i nazar original import sozlamalarini tiklash"):
                base.tab(name="Настройки", root=modal)
                _write_mapping(page, base, modal, original, order_id)
                base.tab(name="Настройки", root=modal)
                case.check("Tiklangan Excel import sozlamalari", original, _read_mapping(page, base, modal))
                base.click(name="Назад", exact=True, root=modal)


def import_goods_row(case, *, product_code, quantity, order_id=None):
    page, base = case.page, OrderPage(case.page)
    with goods_import_settings(case, WORKBOOK_MAPPING, order_id=order_id) as modal:
        heading = page.get_by_role("heading", name="Заказ (импорт ТМЦ)", exact=True)
        preview = modal.locator(".smt-data-row").filter(has_text=case.product).filter(has_text=case.price_type)
        with allure.step(f"Excel qatoridagi ombor, {quantity} dona va narxni tekshirish"):
            content = _workbook(product_code, quantity)
            allure.attach(content, f"Excel import uchun {quantity} dona mahsulot", extension="xlsx")
            modal.locator('input[type="file"]').set_input_files({
                "name": "order-promotion.xlsx",
                "mimeType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                "buffer": content,
            })
            base.click(name="Загрузить файл", exact=True, root=modal)
            base.confirm_biruni("Загрузить выбранный файл?")
            expect(preview).to_have_count(1)
            expect(preview).to_contain_text("Основной склад")
            expect(preview).to_contain_text("Забалансовый")
            expect(preview.locator("input:visible").first).to_have_value(str(quantity))
            expect(preview.get_by_text(re.compile(r"^\s*1\s*000\s*$"))).to_be_visible()
    with allure.step("6 - Tasdiqlangan mahsulotni importdan orderga o‘tkazish"):
        expect(preview).to_have_count(1)
        base.click(name="Добавить выбранные поля", exact=True, root=modal)
        expect(heading).to_be_hidden()
        row = find_imported_goods_row(case, base)
        base.input(label="Кол-во", expect_value=str(quantity))
    return row


def find_imported_goods_row(case, base):
    page = case.page
    row = page.locator(".smt-data-row:visible").filter(has_text=case.price_type).filter(has_text="Основной склад")
    expect(row).to_have_count(1)
    base.b_input(label="Название", expect_value=case.product)
    return row
