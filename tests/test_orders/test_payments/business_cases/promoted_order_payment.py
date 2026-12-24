"""Bonus va chegirmali order: 63 000 so'mni 25 000 + 38 000 bilan yopish."""

import re
from decimal import Decimal

import allure
import pytest

from tests.test_orders.helpers.flows.order import (
    expect_selected_promotions,
    select_promotions,
    start_product_order,
    open_promotions_tab,
    expect_order_identity,
    fill_cash_order_summary,
    existing_order,
    save_order_by_reference,
)
from tests.test_orders.helpers.flows.bonus_order import check_bonus_order
from tests.test_orders.helpers.flows.settlement_order import (
    settle_installments,
    archive_balances,
    payment_baseline,
    post_order_payment,
    verify_archive,
    verify_posted_payment,
)
from tests.test_orders.helpers.discounts import promotion_totals
from tests.test_orders.helpers.flows.order_lines import check_free_line
from tests.test_orders.helpers.flows.settlement import (
    change_order_status,
)
from utils.base_pages.auto_base_page import AutoBasePage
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
    gross, discount = promotion_totals(case, quantity=10, rate="0.10")
    amount = gross - discount
    if amount != Decimal("63000"):
        raise AssertionError("Payment setup narxi 7 000 so'm va skidka 10% bo'lishi kerak")
    with allure.step("1 - Predoplata nol va boshqa order qarzlarini qayd etish"):
        before, debts_before = payment_baseline(case)
    order_id = existing_order(case)
    if not order_id:
        start_product_order(
            case, base, quantity=10, bonus_quantity=1, room=case.room, staff=case.staff,
            caption="2 - Own orderda 10 dona setup mahsuloti",
            unit_price=re.compile(r"^\s*7\s*000\s*$"),
        )
        with allure.step("3 - B1 bonus va 10% skidkani tanlash; jami 63 000"):
            open_promotions_tab(base)
            select_promotions(case, base, "bonus", "discount")
            expect_selected_promotions(page, 2)
            fill_cash_order_summary(base, total="63000", discount="-7000", reference=case.reference, status="Черновик")
        order_id = save_order_by_reference(page, case.reference)
    case.remember_order(order_id)
    with allure.step("4 - Saqlangan own order va bonusning bepul ekanini tekshirish"):
        expect_order_identity(base, order_id, case.client)
        base.form_view(label="Валюта", expect_value="Узбекский сум")
        check_bonus_order(
            case, base, total="63000", quantity=10, price=7000,
            order_caption="Saqlangan bonus va chegirmali order jami (so'm)",
            total_caption="Chegirmadan keyingi mahsulot summasi (so'm)",
        )
        check_free_line(case, base, case.bonus_product, case.promotions["bonus"]["name"], quantity=1)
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
    settle_installments(
        case, order_id, payment, before, debts_before,
        schedule=((Decimal("25000"), Decimal("38000")), (Decimal("38000"), Decimal("0"))),
        verify_step=verify_step,
    )
