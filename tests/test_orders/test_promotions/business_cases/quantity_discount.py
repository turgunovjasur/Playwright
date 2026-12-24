"""ORD-BIZ-03: to'g'ri miqdor chegirmasi, saqlangan qiymat va tanlov."""
import re
import allure
import pytest
from playwright.sync_api import expect
from tests.test_orders.helpers.discounts import promotion_totals
from tests.test_orders.helpers.flows.order import open_promotions_tab
from tests.test_orders.helpers.flows.order_lines import check_paid_line, expect_no_bonus_tab
from tests.test_orders.helpers.flows.order import expect_order_identity, fill_order_reference
from tests.test_orders.helpers.flows.order import existing_order, select_client_product, open_new_order, save_order_by_reference, promotion_card, reopen_order_goods
from utils.base_pages.auto_base_page import AutoBasePage
from tests.runners.helpers.preparation.stock_guard import require_available

pytestmark = [pytest.mark.orders, pytest.mark.order_positive, allure.epic("Orders"), allure.feature("Order biznes flowlari"), allure.story("Miqdor chegirmasi")]


def run_quantity_discount(case):
    """1. Setup klienti uchun 10 dona mahsulotli order ochish.
    2. Faqat 10% chegirmani tanlab 70 000 − 7 000 = 63 000 ni tekshirish.
    3. Draftni saqlash, TTN orqali aynan shu orderni topish va ID olish.
    4. View va qayta ochilgan editda summa, miqdor va aksiya tanlovini tekshirish.
    """
    page, base = case.page, AutoBasePage(case.page)
    gross, discount = promotion_totals(case, quantity=10, rate="0.10")
    expected = format((gross - discount).normalize(), "f")
    order_id = existing_order(case)
    if not order_id:
        require_available(case, 10, bonus_quantity=0)
        open_new_order(page)
        with allure.step("1 - Setup klienti, xona va shtatni tekshirib mahsulotga o'tish"):
            select_client_product(page, case.client, case.product, case.price_type, room=case.room, staff=case.staff)
        with allure.step("2 - Miqdor va aksiyalarni tekshirish"):
            base.input(label="Кол-во", value="10", press_tab=True)
            open_promotions_tab(base)
            card = promotion_card(page, case.promotions["discount"]["name"])
            base.checkbox(locator=card.get_by_role("switch"), expect_checked=False)
            base.checkbox(locator=card.get_by_role("switch"), checked=True)
            expect(page.locator("article [role='switch'][aria-checked='true']")).to_have_count(1)
        with allure.step("3 - Yakunda chegirma 7 000 va to'lov 63 000 bo'lishi"):
            base.click(name="Далее", exact=True)
            base.input(label="Сумма скидки/наценки", expect_value=format((-discount).normalize(), "f"))
            case.check("Order chegirmasi (so'm)", format((-discount).normalize(), "f"), re.sub(r"\s+", "", base.input(label="Сумма скидки/наценки", return_value=True)))
            base.input(label="ИТОГО", expect_value=expected)
            case.check("Saqlashdan oldingi order jami (so'm)", expected, re.sub(r"\s+", "", base.input(label="ИТОГО", return_value=True)))
            fill_order_reference(base, case.reference, "Черновик")
        order_id = save_order_by_reference(page, case.reference)
    case.remember_order(order_id)
    with allure.step("4 - Saqlangan ID, klient, valyuta va order summasi"):
        expect_order_identity(base, order_id, case.client)
        base.form_view(label="Валюта", expect_value="Узбекский сум")
        base.form_view(label="Сумма заказа", expect_value=expected, remove_spaces=True)
        case.check("Saqlangan order jami (so'm)", expected, base.form_view(label="Сумма заказа", return_value=True, remove_spaces=True))
        check_paid_line(case, base, quantity=10, price=7000, total=63000,
                        total_caption="Chegirmadan keyingi mahsulot summasi (so'm)")
        # Bonus yo‘q bo‘lsa viewda bonus tabining o‘zi ko‘rsatilmaydi.
        expect_no_bonus_tab(case, page, "Faqat chegirmali orderda bonus bo'limi soni")
    reopen_order_goods(page)
    with allure.step("5 - Qayta ochilganda 10 dona va tanlangan chegirma saqlanadi"):
        base.input(label="Кол-во", expect_value="10")
        open_promotions_tab(base)
        base.checkbox(locator=promotion_card(page, case.promotions["discount"]["name"]).get_by_role("switch"), expect_checked=True)
        expect(page.locator("article [role='switch'][aria-checked='true']")).to_have_count(1)
        base.click(name="Далее", exact=True)
        base.input(label="ИТОГО", expect_value=expected)
        case.check("Qayta ochilgan order jami (so'm)", expected, re.sub(r"\s+", "", base.input(label="ИТОГО", return_value=True)))
