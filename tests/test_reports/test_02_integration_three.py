from collections import defaultdict
from contextlib import closing
from decimal import Decimal

import allure
import pytest
from openpyxl import load_workbook
from playwright.sync_api import expect

from tests.shared.amounts import parse_amount
from tests.shared.report_exports import records
from tests.shared.warehouse_reports import material_line, material_report
from tests.test_orders.helpers.navigation import open_order_view
from tests.test_reports.flow_report.report_helpers import (
    start_admin_report,
    generate_and_verify_download,
    open_report,
    report_request,
    report_setup,
)
from utils.base_pages import UI_TIMEOUT_MS
from utils.date_utils import resolve_date

pytestmark = [
    pytest.mark.ui_group("Report", independent=True),
    allure.epic("Report Group"),
    allure.feature("Integration Report"),
    allure.story("Integration Three"),
]

REPORT_RENDER_TIMEOUT = UI_TIMEOUT_MS


# ----------------------------------------------------------------------------------------------------------------------

def _check_display_options(base, index, *extra):
    for label in ("Отображать штрих-код", "Отображать артикул код", "Отображать единицу измерения"):
        base.checkbox(label=label, expect_checked=True, index=index)
    for label in extra:
        base.checkbox(label=label, expect_checked=True)
    base.checkbox(label="Отображать идентификатор раздела Б", expect_checked=True, index=index)


def _read_neon(path, report, start, end):
    with closing(load_workbook(path, read_only=True, data_only=True)) as book:
        if book.sheetnames != ["Склады", "Документы", "Остатки"]:
            raise AssertionError(f"NEON: XLSX sahifalari noto‘g‘ri {book.sheetnames}")
        sheets = [list(sheet.values) for sheet in book]
    for index, rows in enumerate(sheets, 1):
        expect(report.locator(f"#sheet{index} tr")).to_have_count(len(rows), timeout=REPORT_RENDER_TIMEOUT)
    warehouses, documents, balances = sheets
    # Склады sahifasida sarlavha yo‘q. 3–4 ustunlar davr, 5–6 ombor kodi va nomi.
    if not warehouses or any((resolve_date(row[2]), resolve_date(row[3])) != (start, end) for row in warehouses):
        raise AssertionError(f"NEON: Склады sahifasida {start}–{end} davri kutilgan")
    main = [row[4] for row in warehouses if row[5] == "Основной склад"]
    if len(main) != 1:
        raise AssertionError(f"NEON: asosiy ombor soni {len(main)}, 1 ta kutilgan")
    docs = records(documents, ("ИД операции", "Дата операции", "Тип перемещения", "Кол-во, в ед. товара", "Цена с НДС"))
    stock = records(balances, ("Код ТП", "Номер склада", "Наименование ТП", "Остаток на начало, в ед. товара", "Дебет", "Кредит", "Остаток на конец, в ед. товара"))
    return docs, stock, main[0]


def _check_stock(stock, warehouse, product, code):
    own = []
    for index, row in enumerate(stock, 2):
        opening = parse_amount(row["Остаток на начало, в ед. товара"] or 0)
        incoming, outgoing = parse_amount(row["Дебет"] or 0), parse_amount(row["Кредит"] or 0)
        closing_qty = parse_amount(row["Остаток на конец, в ед. товара"])
        if opening + incoming - outgoing != closing_qty:
            raise AssertionError(f"NEON Остатки, {index}-qator: {opening} + {incoming} − {outgoing} ≠ {closing_qty}")
        if row["Номер склада"] == warehouse and str(row["Код ТП"]).strip("[]") == code:
            if row["Наименование ТП"] != product:
                raise AssertionError(f"NEON Остатки, {index}-qator: setup mahsulotining nomi mos emas")
            own.append(closing_qty)
    if not own:
        raise AssertionError("NEON: asosiy omborda setup mahsulotining qoldiq qatori topilmadi")
    return sum(own)


def _sales_by_id(documents, start, end):
    sales = defaultdict(Decimal)
    for index, row in enumerate(documents, 2):
        day = resolve_date(row["Дата операции"])
        if not start <= day <= end:
            raise AssertionError(f"NEON Документы, {index}-qator: {day} sana {start}–{end} davridan tashqarida")
        if parse_amount(row["Тип перемещения"]) == 0:
            identity = parse_amount(row["ИД операции"])
            if identity <= 0 or identity != int(identity):
                raise AssertionError(f"NEON Документы, {index}-qator: buyurtma IDsi noto‘g‘ri")
            sales[str(int(identity))] += parse_amount(row["Кол-во, в ед. товара"]) * parse_amount(row["Цена с НДС"])
    return sales


def run_report_integration_three_check(page):
    """Testcase: Integration №3 HTML preview va XLSX downloadini tekshirish.

    1. Setup filialida Integration №3 reportini ochish.
    2. Period va product filterlarining default qiymatlarini tekshirish.
    3. Settings rejimida Documents, Balances va Warehouses ustunlari defaultlarini tekshirish.
    4. HTML preview hosil qilib, uchta nomlangan sheetni ketma-ket ochish.
    5. XLSX va preview qatorlarini, sanalarni va har bir qoldiq tenglamasini tekshirish.
    6. Material hisobotida jami va band miqdordan erkin qoldiqni hisoblab, NEON bilan solishtirish.
    7. Savdo mavjud bo‘lsa bitta buyurtmani ID bo‘yicha ochib summasini tekshirish.
    """
    setup = report_setup()
    product = f"product-pw{setup['code']}"
    product_code = f"c_p_pw{setup['code']}"
    base, run_suffix, today = start_admin_report(page, filial_name=setup["filial_name"])
    month_start = today.replace(day=1)

    with allure.step("1 - Setup filialida Integration №3 reportini ochish"):
        open_report(base, "integration_three", "Интеграция №3 NEON")

    with allure.step("2 - Period va product filterlari defaultlarini tekshirish"):
        base.date_picker(label="Начало периода", date=month_start, auto_fill=True)
        base.date_picker(label="Конец периода", date=today, auto_fill=True)
        base.b_input(label="Характеристики ТМЦ", expect_value="Группа")
        base.checkbox(label="Подтипы характеристик", expect_checked=True)

    with allure.step("3 - Settings ustunlari va nomlash defaultlarini tekshirish"):
        base.tab("Настройки", section=True)
        _check_display_options(base, 0, "Отображать цену реализации", "Отображать цену поставки")
        base.radio("Полное название", expect_checked=True)
        base.radio("Альтернативное название", expect_checked=False)
        _check_display_options(base, 1, "Отображать сумму остатков на начало", "Отображать сумму остатков на конец")
        # base.checkbox(label="Отображать кол-во прихода на склад", expect_checked=True)
        # base.checkbox(label="Отображать кол-во ухода со склада", expect_checked=True)
        base.checkbox(label="Отображать название склада", expect_checked=True)
        base.checkbox(label="Отображать адрес склада", expect_checked=True)
        base.text("Настройки типов документов", "Заказ", "Инвентаризация расход")
        base.tab("Параметры", section=True)

    with allure.step("4 - HTML previewdagi Склады, Документы va Остатки sheetlarini tekshirish"):
        base.click(name="Сформировать", exact=True)
        base.wait_for_loader()
        report = page.frame_locator("iframe.report-frame")
        tabs = report.locator("button.sheet-tab")
        expect(tabs).to_have_count(3, timeout=REPORT_RENDER_TIMEOUT)
        expect(tabs).to_have_text(["Склады", "Документы", "Остатки"])
        expect(tabs.nth(0)).to_have_attribute("data-active", "true")
        expect(report.locator("#sheet1")).to_be_visible(timeout=REPORT_RENDER_TIMEOUT)
        tabs.nth(1).click()
        expect(report.locator("#sheet2")).to_be_visible()
        tabs.nth(2).click()
        expect(report.locator("#sheet3")).to_be_visible()

    with allure.step("5 - XLSX va HTML qatorlari, operatsiya sanalari va ombor qoldiqlari"):
        with report_request(page, "integration_three", setup, dates={"begin_date": month_start, "end_date": today}):
            path = generate_and_verify_download(base, "EXCEL", None, f"integration_three_pw{run_suffix}.xlsx", expected_suffix=".xlsx")
        documents, stock, main = _read_neon(path, report, month_start, today)
        quantity = _check_stock(stock, main, product, product_code)
        sales = _sales_by_id(documents, month_start, today)
        allure.attach(f"Hujjat qatorlari {len(documents)}, qoldiq qatorlari {len(stock)}, sotuvlar {len(sales)}", name="NEON qamrovi", attachment_type=allure.attachment_type.TEXT)

    with allure.step("6 - NEON qoldig‘ini asosiy ombordagi erkin qoldiq bilan solishtirish"):
        row = material_line(material_report(page, include_empty=True), "Основной склад", product)
        physical = parse_amount(row["ИТОГО"] or 0)
        booked = parse_amount(row["Забронировано"] or 0)
        available = parse_amount(row["Доступный остаток"] or 0)
        allure.attach(f"Jami {physical}, band {booked}, erkin {available}, NEON {quantity}", name="Asosiy ombor qoldig‘i", attachment_type=allure.attachment_type.TEXT)
        if physical - booked != available:
            raise AssertionError(f"Material hisoboti: jami {physical} − band {booked} ≠ erkin qoldiq {available}")
        if quantity != available:
            raise AssertionError(f"Asosiy omborda NEON qoldig‘i {quantity}, material hisobotida erkin qoldiq {available}")

    if sales:
        identity = max(sales, key=sales.get)
        with allure.step(f"7 - NEON savdo summasini buyurtma kartasi bilan solishtirish · ID {identity}"):
            open_order_view(base, identity)
            base.form_view(label="ИД заказа", expect_value=identity)
            base.form_view(label="Статус", expect_value="Архив")
            amount = parse_amount(base.form_view(label="Сумма заказа", return_value=True, remove_spaces=True))
            if sales[identity] != amount:
                raise AssertionError(f"Buyurtma {identity}: NEON {sales[identity]}, kartada {amount}")
    else:
        allure.dynamic.parameter("NEON savdosi", "Davrda savdo yo‘q, buyurtma summasi solishtirilmadi", excluded=True)


# ----------------------------------------------------------------------------------------------------------------------

@allure.title("Report-02 - Integration №3 HTML preview va XLSX eksporti")
def test_report_integration_three(page):
    run_report_integration_three_check(page)
