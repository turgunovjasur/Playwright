"""ORD-BIZ-02: boshqa SKUdan bepul bonusning saved/reopen tekshiruvi."""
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

pytestmark = [pytest.mark.orders, pytest.mark.order_positive, allure.epic("Orders"), allure.feature("Order biznes flowlari"), allure.story("Boshqa mahsulot bonusi")]


def run_other_product_bonus(case):
    """1. Setup mahsulotidan 10 dona orderga kiritish.
    2. Boshqa mahsulotdan 1 dona bonusni tanlash; chegirmani tanlamaslik.
    3. 70 000 so'mlik draftni saqlash va bonusning bepul ekanini tekshirish.
    4. Qayta ochishda bonus tanlovi va order summasini tekshirish.
    """
    page, base = case.page, AutoBasePage(case.page)
    order_id = existing_order(case)
    if not order_id:
        start_bonus_order(
            case, base, quantity=10, bonus_quantity=1, caption="1 - Setup klienti va mahsulotidan 10 dona",
        )
        with allure.step("2 - Faqat boshqa mahsulot bonusini yoqish"):
            open_promotions_tab(base)
            bonus = promotion_card(page, case.promotions["bonus"]["name"])
            base.grid(case.bonus_product, "1", root=bonus)
            base.checkbox(locator=bonus.get_by_role("switch"), checked=True)
            base.checkbox(locator=promotion_card(page, case.promotions["discount"]["name"]).get_by_role("switch"), expect_checked=False)
            check_bonus_summary(case, base, selected=1, total="70000", reopened=False)
            fill_bonus_draft(case, base, discount="0", caption="Faqat bonusli order chegirmasi (so'm)")
        order_id = save_order_by_reference(page, case.reference)
    case.remember_order(order_id)
    with allure.step("3 - Saqlangan order 70 000; boshqa mahsulot bonus qatori bepul"):
        check_bonus_order(
            case, base, total="70000", quantity=10, price=7000, total_caption="Mahsulot summasi (so'm)",
        )
        base.grid(case.bonus_product, case.promotions["bonus"]["name"])
        # Viewda bonus qatorining miqdor/narx kataklari alohida tekshiriladi.
        check_free_line(case, base, case.bonus_product, quantity=1)
    reopen_order_goods(page)
    with allure.step("4 - Bonus tanlovi qayta ochilganda saqlanishi"):
        open_promotions_tab(base)
        base.checkbox(locator=promotion_card(page, case.promotions["bonus"]["name"]).get_by_role("switch"), expect_checked=True)
        check_bonus_summary(case, base, selected=1, total="70000", reopened=True)
