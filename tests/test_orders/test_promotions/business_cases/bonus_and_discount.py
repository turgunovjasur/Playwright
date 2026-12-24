"""ORD-BIZ-04 ning saqlash qismi: bonus va chegirma bir orderda."""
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
        require_available(case, 10, bonus_quantity=1)
        open_new_order(page)
        with allure.step("1 - Setup klienti va mahsulotidan 10 dona"):
            select_client_product(page, case.client, case.product, case.price_type)
            base.input(label="Кол-во", value="10", press_tab=True)
        with allure.step("2 - Bonus va 10% chegirmani birga olish"):
            open_promotions_tab(base)
            for key in ("bonus", "discount"):
                base.checkbox(locator=promotion_card(page, case.promotions[key]["name"]).get_by_role("switch"), checked=True)
            expect(page.locator("article [role='switch'][aria-checked='true']")).to_have_count(2)
            base.click(name="Далее", exact=True)
            base.input(label="ИТОГО", expect_value="63000")
            case.check("Saqlashdan oldingi order jami (so'm)", "63000", re.sub(r"\s+", "", base.input(label="ИТОГО", return_value=True)))
            base.input(label="Сумма скидки/наценки", expect_value="-7000")
            case.check("Bonus va chegirmali order chegirmasi (so'm)", "-7000", re.sub(r"\s+", "", base.input(label="Сумма скидки/наценки", return_value=True)))
            fill_order_reference(base, case.reference, "Черновик")
        order_id = save_order_by_reference(page, case.reference)
    case.remember_order(order_id)
    with allure.step("3 - Saqlangan summa va boshqa mahsulot bonusi"):
        base.form_view(label="Сумма заказа", expect_value="63000", remove_spaces=True)
        case.check("Saqlangan order jami (so'm)", "63000", base.form_view(label="Сумма заказа", return_value=True, remove_spaces=True))
        check_paid_line(case, base, quantity=10, price=7000, total=63000,
                        total_caption="Chegirmadan keyingi mahsulot summasi (so'm)")
        base.tab(name="Акция")
        check_free_line(case, base, case.bonus_product, case.promotions["bonus"]["name"], quantity=1)
    reopen_order_goods(page)
    with allure.step("4 - Ikkala aksiya va 63 000 so'm qayta ochilganda saqlanishi"):
        open_promotions_tab(base)
        for key in ("bonus", "discount"):
            base.checkbox(locator=promotion_card(page, case.promotions[key]["name"]).get_by_role("switch"), expect_checked=True)
        expect(page.locator("article [role='switch'][aria-checked='true']")).to_have_count(2)
        base.click(name="Далее", exact=True)
        base.input(label="ИТОГО", expect_value="63000")
        case.check("Qayta ochilgan order jami (so'm)", "63000", re.sub(r"\s+", "", base.input(label="ИТОГО", return_value=True)))
