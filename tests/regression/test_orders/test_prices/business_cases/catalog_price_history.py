"""Order narxi: katalog almashganda eski qoralama va bo‘sh Подбор qiymatni saqlaydi."""
import allure
from playwright.sync_api import expect

from tests.regression.test_orders.helpers.flows.order import open_order_summary, reopen_order_goods
from tests.regression.test_orders.helpers.flows.price_draft import check_edit_price, check_saved_price_draft
from utils.base_pages.auto_base_page import AutoBasePage


def run_original_and_picker(case):
    """1. Eski View/Editni o‘qish. 2. Bo‘sh Подборni yopish. 3. Eski qator va jami."""
    page, base = case.page, AutoBasePage(case.page)
    check_saved_price_draft(case, case.workflow["original_draft"], 1000)
    reopen_order_goods(page)
    with allure.step("Tahrirda tanlovdan oldin ham 2 × 1 000 = 2 000"):
        check_edit_price(case, 1000)
    with allure.step("Подборni ochish va ombor hamda narx turi bo‘shligini tekshirish"):
        base.click(name="Подбор", exact=True)
        heading = page.get_by_role("heading", name="Заказ (подбор)", exact=True)
        expect(heading).to_be_visible()
        picker = page.locator("main:visible").filter(has=page.get_by_role("button", name="Закрыть", exact=True))
        expect(picker).to_have_count(1)
        fields = picker.get_by_role("textbox", name="Выберите...", exact=True)
        expect(fields).to_have_count(2)
        expect(fields.nth(0)).to_have_value("")
        expect(fields.nth(1)).to_have_value("")
    with allure.step("Hech narsani tanlamasdan yopish va saqlangan narxni solishtirish"):
        base.click(name="Закрыть", exact=True, root=picker)
        expect(heading).to_be_hidden()
        check_edit_price(case, 1000)
    open_order_summary(page, expected_total=2000)
