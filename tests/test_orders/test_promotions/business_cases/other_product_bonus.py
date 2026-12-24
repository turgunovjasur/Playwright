"""ORD-BIZ-02: boshqa SKUdan bepul bonusning saved/reopen tekshiruvi."""
import re
import allure
import pytest
from playwright.sync_api import expect
from tests.test_orders.helpers.flows.order import open_promotions_tab
from tests.test_orders.helpers.flows.order_lines import check_free_line, check_paid_line
from tests.test_orders.helpers.flows.order import fill_order_reference
from tests.test_orders.helpers.flows.order import existing_order, select_client_product, open_new_order, save_order_by_reference, promotion_card, reopen_order_goods
from utils.base_pages.auto_base_page import AutoBasePage
from tests.runners.helpers.preparation.stock_guard import require_available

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
        require_available(case, 10, bonus_quantity=1)
        open_new_order(page)
        with allure.step("1 - Setup klienti va mahsulotidan 10 dona"):
            select_client_product(page, case.client, case.product, case.price_type)
            base.input(label="Кол-во", value="10", press_tab=True)
        with allure.step("2 - Faqat boshqa mahsulot bonusini yoqish"):
            open_promotions_tab(base)
            bonus = promotion_card(page, case.promotions["bonus"]["name"])
            base.grid(case.bonus_product, "1", root=bonus)
            base.checkbox(locator=bonus.get_by_role("switch"), checked=True)
            base.checkbox(locator=promotion_card(page, case.promotions["discount"]["name"]).get_by_role("switch"), expect_checked=False)
            expect(page.locator("article [role='switch'][aria-checked='true']")).to_have_count(1)
            base.click(name="Далее", exact=True)
            base.input(label="ИТОГО", expect_value="70000")
            case.check("Saqlashdan oldingi order jami (so'm)", "70000", re.sub(r"\s+", "", base.input(label="ИТОГО", return_value=True)))
            base.input(label="Сумма скидки/наценки", expect_value="0")
            case.check("Faqat bonusli order chegirmasi (so'm)", "0", re.sub(r"\s+", "", base.input(label="Сумма скидки/наценки", return_value=True)))
            fill_order_reference(base, case.reference, "Черновик")
        order_id = save_order_by_reference(page, case.reference)
    case.remember_order(order_id)
    with allure.step("3 - Saqlangan order 70 000; boshqa mahsulot bonus qatori bepul"):
        base.form_view(label="Сумма заказа", expect_value="70000", remove_spaces=True)
        case.check("Saqlangan order jami (so'm)", "70000", base.form_view(label="Сумма заказа", return_value=True, remove_spaces=True))
        check_paid_line(case, base, quantity=10, price=7000, total=70000,
                        total_caption="Mahsulot summasi (so'm)")
        base.tab(name="Акция")
        base.grid(case.bonus_product, case.promotions["bonus"]["name"])
        # Viewda bonus qatorining miqdor/narx kataklari alohida tekshiriladi.
        check_free_line(case, base, case.bonus_product, quantity=1)
    reopen_order_goods(page)
    with allure.step("4 - Bonus tanlovi qayta ochilganda saqlanishi"):
        open_promotions_tab(base)
        base.checkbox(locator=promotion_card(page, case.promotions["bonus"]["name"]).get_by_role("switch"), expect_checked=True)
        expect(page.locator("article [role='switch'][aria-checked='true']")).to_have_count(1)
        base.click(name="Далее", exact=True)
        base.input(label="ИТОГО", expect_value="70000")
        case.check("Qayta ochilgan order jami (so'm)", "70000", re.sub(r"\s+", "", base.input(label="ИТОГО", return_value=True)))
