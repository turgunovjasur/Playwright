"""ORD-BIZ-04 ning saqlash qismi: bonus va chegirma bir orderda."""
import allure
import pytest
from tests.test_orders.helpers.flows.bonus_order import (
    check_bonus_order,
    check_bonus_summary,
    fill_bonus_draft,
    start_bonus_order,
)
from tests.test_orders.helpers.flows.order import open_promotions_tab
from tests.test_orders.helpers.flows.order_lines import check_free_line
from tests.test_orders.helpers.flows.order import existing_order, save_order_by_reference, promotion_card, reopen_order_goods
from utils.base_pages.auto_base_page import AutoBasePage

pytestmark = [pytest.mark.orders, pytest.mark.order_positive, allure.epic("Orders"), allure.feature("Order biznes flowlari"), allure.story("Bonus va chegirma birga")]


def run_bonus_and_discount(case):
    """1. Setup mahsulotidan 10 dona order yaratish.
    2. 10% chegirma va boshqa mahsulot bonusini birga tanlash.
    3. Draftni saqlab 63 000 so'm va bepul bonusni tekshirish.
    4. Qayta ochilganda ikkala aksiya tanlovi saqlanganini tekshirish.

    Jo'natish va to'lov bu testcase qamroviga kirmaydi; alohida flow bo'ladi.
    """
    page, base = case.page, AutoBasePage(case.page)
    order_id = existing_order(case)
    if not order_id:
        start_bonus_order(
            case, base, quantity=10, bonus_quantity=1, caption="1 - Setup klienti va mahsulotidan 10 dona",
        )
        with allure.step("2 - Bonus va 10% chegirmani birga olish"):
            open_promotions_tab(base)
            for key in ("bonus", "discount"):
                base.checkbox(locator=promotion_card(page, case.promotions[key]["name"]).get_by_role("switch"), checked=True)
            check_bonus_summary(case, base, selected=2, total="63000", reopened=False)
            fill_bonus_draft(case, base, discount="-7000", caption="Bonus va chegirmali order chegirmasi (so'm)")
        order_id = save_order_by_reference(page, case.reference)
    case.remember_order(order_id)
    with allure.step("3 - Saqlangan summa va boshqa mahsulot bonusi"):
        check_bonus_order(
            case, base, total="63000", quantity=10, price=7000, total_caption="Chegirmadan keyingi mahsulot summasi (so'm)",
        )
        check_free_line(case, base, case.bonus_product, case.promotions["bonus"]["name"], quantity=1)
    reopen_order_goods(page)
    with allure.step("4 - Ikkala aksiya va 63 000 so'm qayta ochilganda saqlanishi"):
        open_promotions_tab(base)
        for key in ("bonus", "discount"):
            base.checkbox(locator=promotion_card(page, case.promotions[key]["name"]).get_by_role("switch"), expect_checked=True)
        check_bonus_summary(case, base, selected=2, total="63000", reopened=True)
