"""ORD-05..08. Tanlov va Excel orqali balansdagi mahsulotni buyurtmaga olish."""
from contextlib import closing
from io import BytesIO
import re

import allure
from openpyxl import Workbook
from playwright.sync_api import expect

from tests.regression.test_orders.helpers.auth_recovery import RegressionSetupState
from tests.regression.test_orders.helpers.discounts import parse_amount, save_discount_draft
from tests.regression.test_orders.helpers.flows.mixed_units import check_line, open_saved
from tests.regression.test_orders.helpers.flows.order import (
    existing_order, open_new_order, open_order_summary, reopen_order_goods, select_order_client,
)
from tests.regression.test_orders.helpers.flows.order_goods_import import COLUMNS, client_order_ids, goods_import_settings
from tests.regression.test_orders.helpers.flows.price_draft import check_edit_price
from tests.regression.test_orders.helpers.navigation import OrderPage


def _open_goods(case):
    open_new_order(case.page)
    select_order_client(case.page, case.client, room=case.room, staff=case.staff)
    base = OrderPage(case.page)
    with allure.step("1. Tanlangan mijozning mahsulotlar bosqichiga o‘tish"):
        base.click(name="Далее", exact=True)
        base.text("Название", "Кол-во")


def _mapping(ending_row):
    positions = {"Код": "1", "Кол-во": "2", "Балансовый": "3"}
    return {"identify": "PI", "starting": "1", "ending": ending_row,
            "columns": {key: positions.get(key, "") for key in COLUMNS}}


def _upload(case, modal, rows):
    book = Workbook()
    buf = BytesIO()
    try:
        for identity, quantity in rows:
            book.active.append([int(identity), quantity, "Y"])
        book.save(buf)
    finally:
        book.close()
    content = buf.getvalue()
    allure.attach(content, "Buyurtma mahsulotlari", extension="xlsx")
    modal.locator('input[type="file"]').set_input_files({
        "name": "goods.xlsx", "buffer": content,
        "mimeType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    })
    base = OrderPage(case.page)
    base.click(name="Загрузить файл", exact=True, root=modal)
    base.confirm_biruni("Загрузить выбранный файл?")


def _quantity_display(qty):
    # A2 can display -1 as 1 in the numeric editor. The signed line total
    # and the server's rejection of the negative order are checked separately.
    return re.compile(rf"^-?{abs(qty)}$") if qty < 0 else str(qty)


def _preview(case, modal, expected):
    rows = modal.locator(".smt-data-row").filter(has_text=case.product).filter(has_text=case.price_type)
    expect(rows).to_have_count(len(expected))
    for row, qty in zip(rows.all(), expected, strict=True):
        expect(row).to_contain_text("Основной склад")
        expect(row.get_by_text("Балансовый", exact=True)).to_be_visible()
        expect(row.locator('[data-smt-col-key="price"]')).to_have_text(re.compile(r"^\s*100(?:[.,]0+)?\s*$"))
        expect(row.locator('[data-smt-col-key="quantity"] input')).to_have_value(_quantity_display(qty))


def _transfer(case, modal, expected):
    base = OrderPage(case.page)
    with allure.step("6. Faqat tanlangan qatorlarni buyurtmaga ko‘chirish"):
        _preview(case, modal, expected)
        base.click(name="Добавить выбранные поля", exact=True, root=modal)
        expect(case.page.get_by_role("heading", name="Заказ (импорт ТМЦ)", exact=True)).to_be_hidden()
        rows = case.page.locator("smt-table:visible .smt-data-row").filter(has_text=case.price_type)
        expect(rows).to_have_count(len(expected))
        for row, qty in zip(rows.all(), expected, strict=True):
            base.b_input(placeholder="Выберите...", root=row, expect_value=case.product)
            base.input(locator=row.locator('[data-smt-col-key="quantity"] input'), expect_value=_quantity_display(qty))
            expect(row.locator('[data-smt-col-key="sold_amount"]')).to_have_text(str(qty * 100))


def run_import_rows(case, *, quantities, ending_row, expected):
    """1. PI/miqdor/balans. 2. Qator chegarasi. 3. Saqlangan jami va qayta ochilgan miqdor."""
    page, base = case.page, OrderPage(case.page)
    total = sum(expected) * 100
    identity = existing_order(case)
    if not identity:
        _open_goods(case)
        with goods_import_settings(case, _mapping(ending_row)) as modal:
            with allure.step(f"4. Excel’dan {quantities} yuklash va {expected} miqdorlarni kutish"):
                _upload(case, modal, [(case.baseline["product_id"], qty) for qty in quantities])
                _preview(case, modal, expected)
                expect(modal.get_by_text("ТМЦ с данным ИД не найдено", exact=False)).to_have_count(0)
        _transfer(case, modal, expected)
        open_order_summary(page, expected_total=total)
        identity = save_discount_draft(case, total)
    case.remember_order(identity)
    with allure.step("7. Saqlangan ID, narx turi va summa"):
        open_saved(case, {"id": identity, "reference": case.reference})
        base.form_view(label="Валюта", expect_value="Доллар США")
        base.form_view(label="Сумма заказа", expect_value=str(total), remove_spaces=True)
        if len(expected) == 1:
            check_line(case, case.product, case.price_type, quantity=expected[0], price=100, discount=0, net=total)
    reopen_order_goods(page)
    with allure.step("8. Saqlangan qatorlar birlashsa ham jami miqdor va narx saqlanadi"):
        rows = page.locator("smt-table:visible .smt-data-row").filter(has_text=case.price_type)
        expect(rows.first).to_be_visible()
        actual = 0
        for row in rows.all():
            base.b_input(placeholder="Выберите...", root=row, expect_value=case.product)
            value = base.input(locator=row.locator('[data-smt-col-key="quantity"] input'), return_value=True)
            actual += parse_amount(value)
        case.check("Qayta ochilgan umumiy miqdor", sum(expected), actual)
        if len(expected) == 1:
            check_edit_price(case, 100, quantity=expected[0])
    open_order_summary(page, expected_total=total)


def run_invalid_rows(case, directory):
    """1. Faylsiz va bo‘sh fayl. 2. Ikkinchi qator xatosi. 3. Manfiy miqdorni saqlash rad etiladi."""
    page, base = case.page, OrderPage(case.page)
    identity = case.baseline["product_id"]
    with closing(RegressionSetupState(directory / "before-import.json", dict(case.baseline))) as state:
        before = client_order_ids(state.user(), case.client_id)
    _open_goods(case)
    with goods_import_settings(case, _mapping("")) as modal:
        with allure.step("4.1. Faylsiz yuklash rad etiladi"):
            base.click(name="Загрузить файл", exact=True, root=modal)
            base.close_biruni_alert("H02-ANOR677-001")
        with allure.step("4.2. Bo‘sh fayl rad etiladi"):
            _upload(case, modal, [])
            base.close_biruni_alert("A02-01-072")
        with allure.step("4.3. Noma’lum ID ikkinchi qatorda, qolgan ikki miqdor saqlanadi"):
            _upload(case, modal, [(identity, 2), (999999999999, 1), (identity, -1)])
            row = base.grid("ТМЦ с данным ИД не найдено", "999999999999", root=modal)
            expect(base.grid_cell(row, 0)).to_have_text("2")
            _preview(case, modal, (2, -1))
    _transfer(case, modal, (2, -1))
    open_order_summary(page, expected_total=100)
    with allure.step("7. Manfiy miqdorli buyurtmani saqlashga urinish"):
        base.input(label="Номер товарно-транспортной накладной", value=case.reference)
        base.ui_select(label="Статус", value="Черновик")
        base.click(name="Сохранить", exact=True)
        base.confirm_biruni("Сохранить?")
        base.close_biruni_alert('Неверно указано значение "Кол-во заказов"', "-1")
        base.expect_page(heading="Заказ (создание)", url=re.compile(r"order(?:\+|%2[bB])add"))
    with allure.step("8. Shu mijozga yangi buyurtma yozilmagan"):
        with closing(RegressionSetupState(directory / "after-import.json", dict(case.baseline))) as state:
            case.check("Mijozning buyurtma IDlari o‘zgarmadi", before, client_order_ids(state.user(), case.client_id))


def run_picker(case):
    """1. Uch dona tanlash. 2. Olib tashlash va qayta olish. 3. Saqlangan miqdor va narx."""
    page, base = case.page, OrderPage(case.page)
    identity = existing_order(case)
    if not identity:
        _open_goods(case)
        with allure.step("2. Asosiy ombor va USD narx turi bilan tanlovni ochish"):
            base.click(name="Подбор", exact=True)
            heading = page.get_by_role("heading", name="Заказ (подбор)", exact=True)
            expect(heading).to_be_visible()
            picker = page.locator("main:visible").filter(has=page.get_by_role("tab", name=re.compile("^Доступные")))
            expect(picker).to_have_count(1)
            base.b_input(label="Склад", value="Основной склад", clear=True, root=picker)
            base.b_input(label="Тип цены", value=case.price_type, clear=True, root=picker)
        for attempt in (1, 2):
            with allure.step(f"3.{attempt}. Uch dona tanlash va 300 USDni tekshirish"):
                base.tab(name=re.compile("^Доступные"), root=picker)
                base.grid_controller(search=case.product, root=picker)
                row = base.grid(case.product, case.price_type, "Основной склад", root=picker)
                base.input(locator=row.locator('[data-smt-col-key="quantity"] input'), value="3", press_tab=True)
                base.click(name="Выбранные", exact=True, root=row)
                base.tab(name=re.compile("^Выбранные"), root=picker)
                selected = base.grid(case.product, case.price_type, "Основной склад", root=picker)
                base.input(locator=selected.locator('[data-smt-col-key="quantity"] input'), expect_value="3")
                expect(selected.locator('[data-smt-col-key="price"]')).to_have_text("100")
                expect(selected.locator('[data-smt-col-key="sold_amount"]')).to_have_text("300")
                if attempt == 1:
                    base.click(name="Доступные", exact=True, root=selected)
                    expect(selected).to_have_count(0)
        with allure.step("4. Buyurtmaga faqat uch dona o‘tadi"):
            base.click(name="Закрыть", exact=True, root=picker)
            expect(heading).to_be_hidden()
            check_edit_price(case, 100, quantity=3)
        open_order_summary(page, expected_total=300)
        identity = save_discount_draft(case, 300)
    case.remember_order(identity)
    with allure.step("5. Shu IDda bitta mahsulot, uch dona va 300 USD"):
        open_saved(case, {"id": identity, "reference": case.reference})
        base.form_view(label="Валюта", expect_value="Доллар США")
        base.form_view(label="Сумма заказа", expect_value="300", remove_spaces=True)
        check_line(case, case.product, case.price_type, quantity=3, price=100, discount=0, net=300)
