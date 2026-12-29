"""Oddiy order: jo'natish → cashin → 6 000 + 8 000 so'm qarz yopish."""

import re
from decimal import Decimal

import allure
from tests.test_orders.helpers.flows.order import (
    check_saved_total,
    enter_order_product,
    expect_order_identity,
    fill_cash_order_summary,
    existing_order,
    open_new_order,
    save_order_by_reference,
)
from tests.test_orders.helpers.flows.settlement_order import (
    settle_installments,
    archive_balances,
    payment_baseline,
    post_order_payment,
    verify_archive,
    verify_posted_payment,
)
from tests.shared.settlement_reports import check_client_turnover
from tests.test_orders.helpers.flows.sales_report import check_order_report
import pytest

from tests.test_orders.helpers.flows.settlement import (
    change_order_status,
)
from utils.base_pages.auto_base_page import AutoBasePage
from tests.runners.helpers.preparation.stock_guard import require_available
from tests.runners.helpers.retry.checkpoints import reuse as reuse_step, verified as verify_step

pytestmark = [pytest.mark.orders,
              pytest.mark.order_positive, allure.epic("Orders"),
              allure.feature("Order"), allure.story("Qisman va to'liq to'lov")]


def run_partial_full_payment(case):
    """1. Klient boshlang'ich balansini va boshqa order qarzlarini yozib olish.
    2. 2 × 7 000 = 14 000 so'm own order yaratish va bevosita arxivlash.
    3. Auto-offsetsiz 14 000 so'm own cashinni o'tkazish; qarz saqlanadi.
    4. Aynan shu orderga 6 000 ajratish: qolgan qarz/predoplata 8 000.
    5. Qolgan 8 000 ajratish: own qarz yopiladi, boshlang'ich balans qaytadi.
    6. Har bosqichda boshqa order qarzlari o'zgarmaganini tekshirish.

    API faqat tashqi setupda. Yaratilgan order/to'lovlar saqlanadi, cleanup yo'q.
    """
    page, base = case.page, AutoBasePage(case.page)
    amount = Decimal("14000")
    with allure.step("1 - Bir to'lov manbai uchun predoplata nol; boshqa qarzlarni qayd etish"):
        before, debts_before = payment_baseline(case)
    order_id = existing_order(case)
    if not order_id:
        require_available(case, 2, bonus_quantity=0)
        open_new_order(page)
        with allure.step("2 - Setup klienti uchun 2 dona mahsulot va 14 000 so'm order"):
            enter_order_product(
                case, base, quantity=2, room=case.room, staff=case.staff, unit_price=re.compile(r"^\s*7\s*000\s*$"),
            )
            fill_cash_order_summary(base, total=str(amount), discount="0", reference=case.reference, status="Черновик")
        order_id = save_order_by_reference(page, case.reference)
    case.remember_order(order_id)
    with allure.step("3 - Saqlangan own order ID, klient, valyuta va summa"):
        expect_order_identity(base, order_id, case.client)
        base.form_view(label="Валюта", expect_value="Узбекский сум")
        check_saved_total(case, base, str(amount), "Saqlangan oddiy order jami (so'm)")
    with allure.step("4 - Orderni bevosita Черновик → Архив o‘tkazish"):
        change_order_status(page, order_id, current="Черновик", target="Архив")
    archived, debts = archive_balances(before, debts_before, order_id, amount)
    if not reuse_step("payment_archive_verified"):
        with allure.step("5 - Own qarz 14 000; boshqa orderlar va boshlang'ich ochiq order summasi saqlanadi"):
            verify_archive(case, archived, debts)
        check_order_report(case, order_id, [(case.product, 2, amount)])
        check_client_turnover(case, archived["balance"])
        verify_step("payment_archive_verified")
    with allure.step("6 - Own 14 000 so'm cashinni auto-offsetsiz o'tkazish"):
        payment = post_order_payment(case, order_id, amount)
    with allure.step("7 - Cashin qarzni o'zgartirmaydi, predoplatani 14 000 oshiradi"):
        if not reuse_step("payment_cashin_verified"):
            balance = verify_posted_payment(case, archived, debts, amount)
            check_client_turnover(case, balance)
            verify_step("payment_cashin_verified")
    settle_installments(
        case, order_id, payment, before, debts_before,
        schedule=((Decimal("6000"), Decimal("8000")), (Decimal("8000"), Decimal("0"))),
        verify_step=verify_step, check_turnover=check_client_turnover,
    )
