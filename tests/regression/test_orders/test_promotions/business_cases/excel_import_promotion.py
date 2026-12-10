"""A2 Order. Xuddi shu mahsulot qo‘lda yoki Excel’dan kiritilganda A5→B1 bonusi."""

import re

import allure
from playwright.sync_api import expect

from tests.regression.test_orders.helpers.flows.sales_report import check_order_report
from tests.regression.test_orders.helpers.discounts import check_saved_amounts, set_line_discount_amount, set_order_discount_amount
from tests.regression.test_orders.helpers.flows.mixed_units import save_draft
from tests.regression.test_orders.helpers.flows.order_goods_import import import_goods_row
from tests.regression.test_orders.helpers.flows.order import (
    select_order_client, existing_order, open_new_order, open_order_summary, promotion_card, reopen_order_goods,
    save_order_by_reference, select_order_product,
)
from tests.regression.test_orders.helpers.navigation import OrderPage


def _open_goods(case):
    base = OrderPage(case.page)
    open_new_order(case.page)
    with allure.step("1 - Guruh klientini tanlab ТМЦ bosqichini ochish"):
        select_order_client(case.page, case.client, room=case.room, staff=case.staff)
        base.click(name="Далее", exact=True)
        base.text("Название", "Кол-во")


def _eligible_bonus(case):
    base = OrderPage(case.page)
    base.tab(name=re.compile(r"^Акции"))
    card = promotion_card(case.page, case.promotions["bonus"]["name"])
    base.grid(case.bonus_product, "1", root=card)
    switch = card.get_by_role("switch")
    base.checkbox(locator=switch, expect_checked=False)
    return switch


def _check_saved_draft(case, order_id, reference):
    base = OrderPage(case.page)
    for label, expected in (
        ("ИД заказа", order_id), ("Номер ТТН", reference), ("Статус", "Черновик"),
        ("Клиент", case.client), ("Тип оплаты", "Перечисление"),
    ):
        base.form_view(label=label, expect_value=expected)
    base.form_view(label="Сумма заказа", expect_value="4300", remove_spaces=True)
    base.form_view(label="Сумма скидки/наценки на заказ", expect_value="-200", remove_spaces=True)
    grid = case.page.locator("smt-table:visible").last
    expect(grid.locator(".smt-data-row")).to_have_count(1)
    row = base.grid(case.product, case.price_type, "Основной склад", root=grid)
    headers = [" ".join(v.split()) for v in grid.locator(".smt-grid-header [data-smt-col-key]").all_text_contents()]
    for label, expected in (("Количество заказа", "5"), ("Цена", "1000"),
                            ("Сумма скидки/наценки", "-500"), ("Итого", "4500")):
        case.check(f"Saqlangan mahsulot: {label}", expected,
                   base.grid_cell(row, headers.index(label), return_value=True, remove_spaces=True))
    expect(case.page.get_by_role("tab", name="Акция", exact=True)).to_have_count(0)


def run_direct_entry_control(case):
    """Qo‘lda kiritilgan 5 donalik, 4 300 so‘mlik o‘tkazma qoralamasini saqlash."""
    base = OrderPage(case.page)
    order_id = existing_order(case)
    if not order_id:
        _open_goods(case)
        with allure.step("Qo‘lda kiritilgan 5 × 1000 – 5 × 100 = 4500 so‘mlik mahsulot"):
            row = select_order_product(case.page, case.product, case.price_type)
            base.input(label="Кол-во", value="5", press_tab=True)
            set_line_discount_amount(case, row, -100)
            open_order_summary(case.page, expected_total="4500")
        with allure.step("O‘tkazma, yana 200 so‘m chegirma va noyob TTN bilan qoralamani saqlash"):
            base.b_input(label="Тип оплаты", value="Перечисление", clear=True)
            base.ui_select(label="Статус", value="Черновик")
            set_order_discount_amount(case, -200)
            base.input(label="ИТОГО", expect_value="4300")
            base.input(label="Номер товарно-транспортной накладной", value=case.reference)
            order_id = save_order_by_reference(case.page, case.reference)
    case.remember_order(order_id)
    case.workflow["import_draft"] = {"id": order_id, "reference": case.reference}
    case.checkpoint()
    _check_saved_draft(case, order_id, case.reference)


def run_promotion_after_excel_import(case, *, product_code):
    """1. Saqlangan qoralamani Edit’da oching, nazorat bonusini tekshirib mahsulotni olib tashlang.
    2. Guruh tovari kodi, N va 3 yozilgan faylni yuklang, qator va narxni tekshiring.
    3. Mappingni tiklab, mahsulotni orderga o‘tkazing.
    4. 5 × 1000 − 5 × 100 − 200 = 4300 va aynan bir dona bonusni tekshiring.
    """
    page = case.page
    base = OrderPage(page)
    draft = case.workflow["import_draft"]
    view_route = "trade/tdeal/order/order_view?deal_id=" + draft["id"]
    with allure.step("1 - Saqlangan qoralamada bonus borligini tekshirib yagona mahsulot qatorini o‘chirish"):
        base.open_route(view_route, heading="Заказ / Просмотр")
        _check_saved_draft(case, draft["id"], draft["reference"])
        reopen_order_goods(page)
        _eligible_bonus(case)
        base.tab(name="Товар")
        row = page.locator(".smt-data-row:visible").filter(has_text=case.price_type).filter(has_text="Основной склад")
        expect(row).to_have_count(1)
        base.b_input(label="Название", expect_value=case.product)
        base.click(name="Удалить", exact=True, root=row)
        expect(row).to_have_count(0)
    row = import_goods_row(case, product_code=product_code, quantity=3, order_id=draft["id"])
    with allure.step("7 - 3 donani 5 ga o‘zgartirish va har donaga −100 chegirma kiritish"):
        base.input(label="Кол-во", value="5", press_tab=True)
        set_line_discount_amount(case, row, -100)
        expect(row.get_by_text(re.compile(r"^\s*4\s*500\s*$"))).to_be_visible()
        open_order_summary(page)
    with allure.step("8 - O‘tkazma va avvalgi −200 so‘mlik order chegirmasidan so‘ng jami 4 300"):
        base.b_input(label="Тип оплаты", value="Перечисление", clear=True)
        base.ui_select(label="Статус", value="Черновик")
        toggle = page.get_by_role("button", name="Скидка/наценка", exact=True)
        if toggle.locator('svg-icon[aria-label="percent-01-icon"]').is_visible():
            set_order_discount_amount(case, -200)
        else:
            expect(toggle.locator('svg-icon[aria-label="bank-note-01-icon"]')).to_be_visible()
            base.input(label="Скидка/наценка к заказу", value="-200", press_tab=True)
            base.input(label="Скидка/наценка к заказу", expect_value="-200")
        base.input(label="ИТОГО", expect_value="4300")
    with allure.step("9 - Tahrir saqlanmasidan oldin mos aksiyadan 1 dona bepul bonusni tanlash"):
        base.click(name="Назад", exact=True)
        base.checkbox(locator=_eligible_bonus(case), checked=True)
    with allure.step("10 - Tahrirni saqlamasdan chiqib dastlabki qoralama va TTNni qayta tekshirish"):
        base.open_route(view_route, heading="Заказ / Просмотр")
        _check_saved_draft(case, draft["id"], draft["reference"])


def run_saved_excel_bonus(case, *, product_code):
    """1. Excel’dan 5 dona yuklang. 2. Bepul bonusni tanlab qoralamani saqlang.
    3. Aynan shu buyurtmani ochib tovar, bonus va yakuniy summani tekshiring.
    """
    order_id = existing_order(case)
    if not order_id:
        _open_goods(case)
        import_goods_row(case, product_code=product_code, quantity=5)
        with allure.step("5 dona uchun taklif qilingan 1 dona bonusni tanlash"):
            OrderPage(case.page).checkbox(locator=_eligible_bonus(case), checked=True)
        order_id = save_draft(case, 5000)
    case.remember_order(order_id)
    with allure.step("TTN bo‘yicha qayta ochilgan buyurtmada 5 dona tovar, 1 bepul bonus va 5 000 so‘m"):
        OrderPage(case.page).form_view(label="Номер ТТН", expect_value=case.reference)
        check_saved_amounts(case, quantity=5, unit_price=1000, line_discount=0, line_total=5000,
                            order_discount=0, total=5000, bonus=True)
    check_order_report(case, order_id, [(case.product, 5, 5000), (case.bonus_product, 1, 0)])
