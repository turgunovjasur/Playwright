"""ORD-12..14. Miqdor, summa va siklik aksiya chegaralari."""
import re
from decimal import Decimal

import allure
from playwright.sync_api import expect

from tests.regression.helpers.preparation.stock_guard import require_available
from tests.regression.helpers.retry.reconcile import is_retry
from tests.regression.helpers.retry.state import RetryBlocked
from tests.regression.test_orders.helpers.discounts import save_discount_draft
from tests.regression.test_orders.helpers.flows.mixed_units import check_line, open_saved, start_goods
from tests.regression.test_orders.helpers.flows.order import existing_order, open_order_summary, promotion_card
from tests.regression.test_orders.helpers.flows.order_status import cancel_order, restore_order
from tests.regression.test_orders.helpers.flows.settlement import change_order_status
from tests.regression.test_orders.helpers.flows.stock import read_stock
from tests.regression.test_orders.helpers.navigation import OrderPage


def _check_choice(case, name, *, quantity, bonus, discount, previous, first):
    page, base = case.page, OrderPage(case.page)
    gross = quantity * 100
    with allure.step(f"{quantity} dona, {gross} USD uchun oldingi tanlovsiz narxni tekshirish"):
        if not first:
            base.click(name="Назад", exact=True)
            if previous:
                base.tab(name=re.compile("^Акции"))
                base.checkbox(locator=promotion_card(page, name).get_by_role("switch"), checked=False)
            base.tab(name="Товар")
        base.input(label="Кол-во", value=str(quantity), press_tab=True)
        open_order_summary(page, expected_total=gross)
        base.input(label="Сумма скидки/наценки", expect_value="0")
    with allure.step(f"{name} uchun bonus {bonus} dona, chegirma {discount} USD"):
        base.click(name="Назад", exact=True)
        base.tab(name=re.compile("^Акции"))
        base.wait_for_loader()
        if bonus or discount:
            card = promotion_card(page, name)
            toggle = card.get_by_role("switch")
            base.checkbox(locator=toggle, expect_checked=False)
            if bonus:
                reward = base.grid(case.bonus_product, root=card)
                expect(reward.locator('[data-smt-col-key="value"]')).to_have_text(str(bonus))
            base.checkbox(locator=toggle, checked=True)
        else:
            expect(page.locator("article").filter(has=page.get_by_text(name, exact=True))).to_have_count(0)
        expect(page.locator("article [role='switch'][aria-checked='true']")).to_have_count(int(bool(bonus or discount)))
        open_order_summary(page, expected_total=gross - discount)
        base.input(label="Сумма скидки/наценки", expect_value=str(-discount))
        summary = page.locator("smt-table:visible").filter(has_text="Общее кол-во")
        quantities = base.grid("Общее кол-во", root=summary)
        headers = summary.locator(".smt-grid-header [data-smt-col-key]")
        labels = [text.strip() for text in headers.all_text_contents()]
        expect(base.grid_cell(quantities, labels.index("Акция"))).to_have_text(
            re.compile(rf"^\s*Кол-во\s*:\s*{bonus}\s*$")
        )


def _check_saved(case, order, name, quantity, bonus, discount):
    total = quantity * 100 - discount
    base = open_saved(case, order)
    base.form_view(label="Валюта", expect_value="Доллар США")
    base.form_view(label="Сумма заказа", expect_value=str(total), remove_spaces=True)
    base.form_view(label="Сумма скидки/наценки на заказ", expect_value="0", remove_spaces=True)
    check_line(case, case.product, case.price_type, quantity=quantity, price=100, discount=-discount, net=total)
    if not bonus:
        expect(case.page.get_by_role("tab", name="Акция", exact=True)).to_have_count(0)
        return
    base.tab(name="Акция")
    grid = case.page.locator("smt-table:visible").last
    expect(grid.locator(".smt-data-row")).to_have_count(1)
    row = base.grid(case.bonus_product, name, "Основной склад", root=grid)
    headers = [label.strip() for label in grid.locator(".smt-grid-header [data-smt-col-key]").all_text_contents()]
    for label, value in (("Количество продажи", str(bonus)), ("Цена", "0"), ("Итого", "0")):
        expect(base.grid_cell(row, headers.index(label))).to_have_text(value)


def _draft(case, key, checks):
    name = case.promotions[key]["name"]
    identity = existing_order(case)
    if not identity:
        require_available(case, 6, bonus_quantity=max(bonus for _, bonus, _ in checks))
        start_goods(case)
        selected = False
        for index, (quantity, bonus, discount) in enumerate(checks):
            _check_choice(case, name, quantity=quantity, bonus=bonus, discount=discount,
                          previous=selected, first=index == 0)
            selected = bool(bonus or discount)
        identity = save_discount_draft(case, quantity * 100 - discount)
    order = {"id": identity, "reference": case.reference}
    case.remember_order(identity)
    with allure.step("Saqlangan tovar, chegirma va bonusni qayta o‘qish"):
        _check_saved(case, order, name, *checks[-1])
    return order


def run_quantity_range(case):
    """1. 3 va 5 dona oralig‘ida bitta bonus tanlash. 2. Qayta tanlovni saqlash."""
    _draft(case, "bonus", [(2, 0, 0), (3, 1, 0), (5, 1, 0), (6, 0, 0), (3, 1, 0)])


def run_amount_range(case):
    """1. 300 va 500 USD chegaralarida 10 foizni tekshirish. 2. 270 USD qoralamani ochish."""
    _draft(case, "discount", [(2, 0, 0), (3, 0, 30), (5, 0, 50), (6, 0, 0), (3, 0, 30)])


def _stock(case, reserved):
    for key, physical, booked in (("product_id", 12, 6), ("product_id_usa", 4, 2)):
        quantity = Decimal(booked if reserved else 0)
        actual = read_stock(case, "Основной склад", product_id=case.baseline[key])
        case.check(f"{key} qoldig‘i va rezervi",
                   {"physical": Decimal(physical), "booked": quantity, "available": physical - quantity}, actual)


def run_cyclic_bonus(case):
    """1. Har uch donaga bitta bonusni tekshirish. 2. Ikkala rezervni yaratish va qaytarish."""
    if is_retry():
        raise RetryBlocked("Siklik aksiya rezervi va tiklash amali takrorlanmaydi")
    order = _draft(case, "cyclic", [
        (2, 0, 0), (3, 1, 0), (5, 1, 0), (6, 2, 0), (2, 0, 0), (3, 1, 0), (6, 2, 0),
    ])
    with allure.step("Oltita tovar va ikki bonus bir martadan band qilinadi"):
        _stock(case, False)
        change_order_status(case.page, order["id"], current="Черновик", target="Новый")
        _stock(case, True)
    with allure.step("Bekor qilinganda ikkala rezerv ham bo‘shaydi"):
        cancel_order(case.page, order_id=order["id"], client=case.client, amount="600")
        _stock(case, False)
    with allure.step("Qoralamaga qaytganda bonus saqlanadi va yangi rezerv yo‘q"):
        restore_order(case, order, amount=600)
        _check_saved(case, order, case.promotions["cyclic"]["name"], 6, 2, 0)
        _stock(case, False)
