"""ORD-17. Yukxatning HTML nusxasi va saqlangan buyurtma."""
import re

import allure
from playwright.sync_api import expect

from tests.regression.test_orders.helpers.flows.mixed_units import select_saved_order
from tests.regression.test_orders.helpers.flows.price_draft import create_price_draft
from tests.regression.test_orders.helpers.navigation import OrderPage
from utils.base_pages.auto_base_page import AutoBasePage


def run_invoice_four(case, product_code):
    """1. USD qoralama. 2. ID orqali tanlash. 3. Yukxat. 4. Qator va yakuniy summani tekshirish."""
    page, base = case.page, OrderPage(case.page)
    quantity, unit_price, total = 2, 100, 200
    with allure.step("1. Saqlangan buyurtma va ikki donaning narxi"):
        create_price_draft(case, key="invoice", price=unit_price)
        base.form_view(label="Валюта", expect_value="Доллар США")
    with allure.step("2. Faqat shu buyurtmaning qatorini ochish"):
        select_saved_order(case, case.workflow["invoice"], "Заказы")
    with allure.step("3. 4-sonli yukxatni HTML oynasida ochish"):
        base.click(name="Накладные", exact=True)
        with page.expect_popup() as popup:
            base.click(locator=page.get_by_text("Накладная № 4 (2012)", exact=True).filter(visible=True))
        report_page = popup.value
        report_base = AutoBasePage(report_page)
    try:
        report_base.expect_page(url="invoice_four:run")
        with allure.step("4. Yukxat sarlavhasi, mahsulot qatori va jami"):
            report_base.text(case.reference, case.client, "Доллар США", root="body")
            header = report_page.get_by_role("row").filter(has=report_page.get_by_role("cell", name="Наименование ТМЦ", exact=True))
            expect(header).to_have_count(1)
            labels = [" ".join(text.split()) for text in header.get_by_role("cell").all_text_contents()]
            required = ("Код ТМЦ", "Наименование ТМЦ", "Количество", "Цена", "Сумма")
            missing = [label for label in required if label not in labels]
            if missing:
                raise AssertionError(f"Nakladnoy ustunlari yetishmaydi: {missing}; mavjud: {labels}")

            product_row = report_page.get_by_role("row").filter(has=report_page.get_by_role("cell", name=case.product, exact=True))
            expect(product_row).to_have_count(1)
            cells = product_row.get_by_role("cell")
            expect(cells.nth(labels.index("Код ТМЦ"))).to_have_text(product_code)
            for label, expected in (("Количество", quantity), ("Цена", unit_price), ("Сумма", total)):
                expect(cells.nth(labels.index(label))).to_have_text(re.compile(rf"^\s*{expected}(?:\.0+)?\s*$"))
            footer = report_page.get_by_role("row").filter(has=report_page.get_by_role("cell", name="Сумма со скидкой/наценкой", exact=True))
            expect(footer).to_have_count(1)
            expect(footer.get_by_role("cell").last).to_have_text(re.compile(rf"^\s*{total}(?:\.0+)?\s*$"))
            allure.attach(report_page.screenshot(full_page=True), "Order invoice HTML", allure.attachment_type.PNG)
    finally:
        report_page.close()
