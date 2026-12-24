"""Bonus va chegirmali order: 63 000 so'mni 25 000 + 38 000 bilan yopish."""

import re
from decimal import Decimal

import allure
import pytest
from playwright.sync_api import expect

from tests.test_orders.helpers.flows.settlement_order import (
    allocate_installment,
    archive_balances,
    payment_baseline,
    post_order_payment,
    verify_archive,
    verify_payment_complete,
    verify_posted_payment,
)
from tests.shared.grid_columns import column_index, grid_labels
from tests.test_orders.helpers.flows.order import existing_order, select_client_product, open_new_order, promotion_card, save_order_by_reference
from tests.test_orders.helpers.flows.settlement import (
    change_order_status,
)
from utils.base_pages.auto_base_page import AutoBasePage
from tests.runners.helpers.preparation.stock_guard import require_available
from tests.runners.helpers.retry.checkpoints import reuse as reuse_step, verified as verify_step

pytestmark = [pytest.mark.orders,
              pytest.mark.order_positive, allure.epic("Orders"),
              allure.feature("Order"), allure.story("Aksiya va chegirmali order to'lovi")]


def run_promoted_order_payment(case):
    """1. Boshlang'ich balans va boshqa order qarzlarini yozib olish.
    2. A10 × 7 000, 10% skidka va bepul B1 bilan 63 000 so'm order yaratish.
    3. Saqlangan narx, miqdor, 63 000 total va B1/0 so'mni tekshirish.
    4. Bevosita Черновик → Архив: qarz aynan 63 000 bo‘ladi.
    5. Auto-offsetsiz 63 000 so'm own cashin yaratish va o'tkazish.
    6. Faqat own orderga 25 000, keyin 38 000 ajratib qarzni yopish.
    7. Bonus uchun qarz chiqmasligi va boshqa qarzlar o'zgarmasligini tekshirish.
    """
    page, base = case.page, AutoBasePage(case.page)
    gross = Decimal("10") * Decimal(case.promotions["unit_price"])
    discount = gross * Decimal("0.10")
    amount = gross - discount
    if amount != Decimal("63000"):
        raise AssertionError("Payment setup narxi 7 000 so'm va skidka 10% bo'lishi kerak")
    with allure.step("1 - Predoplata nol va boshqa order qarzlarini qayd etish"):
        before, debts_before = payment_baseline(case)
    order_id = existing_order(case)
    if not order_id:
        require_available(case, 10, bonus_quantity=1)
        open_new_order(page)
        with allure.step("2 - Own orderda 10 dona setup mahsuloti"):
            base.b_input(label="Рабочая зона", expect_value=case.room)
            base.b_input(label="Штат", expect_value=case.staff)
            select_client_product(page, case.client, case.product, case.price_type)
            base.input(label="Кол-во", value="10", press_tab=True)
            expect(page.locator("smt-table:visible .smt-data-row [data-smt-col-key=price]").first).to_have_text(re.compile(r"^\s*7\s*000\s*$"))
        with allure.step("3 - B1 bonus va 10% skidkani tanlash; jami 63 000"):
            base.tab(name=re.compile(r"^Акции"))
            for key in ("bonus", "discount"):
                card = promotion_card(page, case.promotions[key]["name"])
                base.checkbox(locator=card.get_by_role("switch"), checked=True)
            expect(page.locator("article [role='switch'][aria-checked='true']")).to_have_count(2)
            base.click(name="Далее", exact=True)
            base.b_input(label="Тип оплаты", value="Наличные деньги", clear=True)
            base.input(label="ИТОГО", expect_value="63000")
            base.input(label="Сумма скидки/наценки", expect_value="-7000")
            base.input(label="Номер товарно-транспортной накладной", value=case.reference)
            base.ui_select(label="Статус", value="Черновик")
        order_id = save_order_by_reference(page, case.reference)
    case.remember_order(order_id)
    with allure.step("4 - Saqlangan own order va bonusning bepul ekanini tekshirish"):
        base.form_view(label="ИД заказа", expect_value=order_id)
        base.form_view(label="Клиент", expect_value=case.client)
        base.form_view(label="Валюта", expect_value="Узбекский сум")
        base.form_view(label="Сумма заказа", expect_value="63000", remove_spaces=True)
        case.check("Saqlangan bonus va chegirmali order jami (so'm)", "63000", base.form_view(label="Сумма заказа", return_value=True, remove_spaces=True))
        paid_grid = page.locator("smt-table:visible").last
        expect(paid_grid.locator(".smt-data-row")).to_have_count(1)
        paid_row = base.grid(case.product, root=paid_grid)
        labels = grid_labels(paid_grid)
        for label, value in (("Количество заказа", r"10"), ("Цена", r"7\s*000"), ("Итого", r"63\s*000")):
            expect(base.grid_cell(paid_row, column_index(labels, label))).to_have_text(re.compile(r"^\s*" + value + r"\s*$"))
            expected_cells = {"Количество заказа": ("Mahsulot miqdori (dona)", "10"), "Цена": ("Mahsulot narxi (so'm)", "7000"), "Итого": ("Chegirmadan keyingi mahsulot summasi (so'm)", "63000")}
            caption, expected_cell = expected_cells[label]
            case.check(caption, expected_cell, base.grid_cell(paid_row, column_index(labels, label), return_value=True, remove_spaces=True))
        base.tab(name="Акция")
        bonus_grid = page.locator("smt-table:visible").last
        expect(bonus_grid.locator(".smt-data-row")).to_have_count(1)
        bonus_row = base.grid(case.bonus_product, case.promotions["bonus"]["name"], root=bonus_grid)
        labels = grid_labels(bonus_grid)
        for label, value in (("Количество продажи", "1"), ("Цена", "0"), ("Итого", "0")):
            expect(base.grid_cell(bonus_row, column_index(labels, label))).to_have_text(value)
            caption = {"Количество продажи": "Bonus miqdori (dona)", "Цена": "Bonus narxi (so'm)", "Итого": "Bonus summasi (so'm)"}[label]
            case.check(caption, value, base.grid_cell(bonus_row, column_index(labels, label), return_value=True, remove_spaces=True))
    with allure.step("5 - Bonus va skidkali orderni bevosita Черновик → Архив o‘tkazish"):
        change_order_status(page, order_id, current="Черновик", target="Архив")
    archived, debts = archive_balances(before, debts_before, order_id, amount)
    if not reuse_step("payment_archive_verified"):
        with allure.step("6 - Bonus uchun qo'shimcha qarz yo'q: own qarz aynan 63 000"):
            verify_archive(case, archived, debts)
        verify_step("payment_archive_verified")
    with allure.step("7 - 63 000 so'm own cashinni avtomatik qarz yopishsiz o'tkazish"):
        payment = post_order_payment(case, order_id, amount)
        if not reuse_step("payment_cashin_verified"):
            verify_posted_payment(case, archived, debts, amount)
            verify_step("payment_cashin_verified")
    for step, installment, remaining in ((8, Decimal("25000"), Decimal("38000")),
                                         (9, Decimal("38000"), Decimal("0"))):
        stage = "payment_offset_verified:" + str(installment)
        if reuse_step(stage):
            continue
        with allure.step(f"{step} - Own orderga {installment} so'm ajratish; qolgan qarz {remaining}"):
            allocate_installment(
                case, order_id, payment, before, debts_before, installment=installment, remaining=remaining,
            )
            verify_step(stage)

    verify_payment_complete(case, before, debts_before)
