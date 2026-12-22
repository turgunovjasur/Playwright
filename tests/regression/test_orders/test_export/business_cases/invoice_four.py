"""ORD-17. Yukxatning HTML nusxasi va saqlangan buyurtma."""
import re

import allure
from playwright.sync_api import expect

from tests.regression.test_orders.helpers.discounts import parse_amount
from tests.regression.test_orders.helpers.flows.mixed_units import select_saved_order
from tests.regression.test_orders.helpers.flows.price_draft import create_price_draft
from tests.regression.test_orders.helpers.navigation import OrderPage
from utils.base_pages.auto_base_page import AutoBasePage

INVOICE = "Накладная № 4 (2012)"
# Smartup's menu number and internal report name differ.
REPORT_ROUTE = "trade/rep/tdeal/invoices/invoice_five"


def _invoice_options(case, base, item):
    """Read the selected template's display options without changing the user's settings."""
    base.click(name="Настройки", root=item.locator(".."), exact=True)
    base.expect_page(heading=INVOICE, url=REPORT_ROUTE)
    fields = ("имя клиента", "валюту", "код ТМЦ", "цену")
    enabled = {field for field in fields if base.checkbox(label=f"Отображать {field}", return_value=True)}
    # Playwright uses /.../ delimiters for the checkbox accessible-name pattern.
    discount_label = re.compile(r"^\s*Отображать сумму скидки\/наценки\s*$")
    if base.checkbox(label=discount_label, return_value=True):
        enabled.add("сумму скидки/наценки")
    base.click(name="Закрыть", exact=True)
    base.expect_page(heading="Заказы", url="order_list")
    if not case.page.get_by_role("button", name="Накладные", exact=True).is_visible():
        select_saved_order(case, case.workflow["invoice"], "Заказы")
    return enabled


def _check_invoice(case, report, options, product_code, quantity, unit_price):
    total = quantity * unit_price
    invoice = AutoBasePage(report)
    invoice.expect_page(url=f"{REPORT_ROUTE}:run")
    title = re.compile(rf"Накладная\s*:\s*№\s*{re.escape(case.reference)}(?=\s|$)")
    expect(report.get_by_role("row").filter(has_text=title)).to_have_count(1)
    for option, value in (("имя клиента", case.client), ("валюту", "Доллар США")):
        if option in options:
            invoice.text(value, root="body")

    rows = report.get_by_role("row")

    def row_with(value):
        row = rows.filter(has=report.get_by_role("cell", name=value, exact=True))
        expect(row).to_have_count(1)
        return row.get_by_role("cell")

    header = row_with("Наименование ТМЦ")
    labels = [" ".join(text.split()) for text in header.all_text_contents()]
    required = ["Наименование ТМЦ", "Количество", "Сумма"]
    if "код ТМЦ" in options:
        required.append("Код ТМЦ")
    if "цену" in options:
        required.append("Цена")
    for label in required:
        case.check(f"Yukxatda {label} ustuni yagona", 1, labels.count(label))

    cells = row_with(case.product)
    expect(cells.nth(labels.index("Наименование ТМЦ"))).to_have_text(case.product)
    if "Код ТМЦ" in labels:
        expect(cells.nth(labels.index("Код ТМЦ"))).to_have_text(product_code)
    units = parse_amount(cells.nth(labels.index("Количество")).inner_text())
    amount = parse_amount(cells.nth(labels.index("Сумма")).inner_text())
    case.check("Yukxatdagi miqdor", quantity, units)
    case.check("Yukxatdagi qator summasi", total, amount)
    case.check("Bir dona uchun hisoblangan narx", unit_price, amount / units)
    if "Цена" in labels:
        case.check("Yukxatdagi narx", unit_price, parse_amount(cells.nth(labels.index("Цена")).inner_text()))

    footer = row_with("Итого")
    case.check("Yukxatdagi jami summa", total, parse_amount(footer.last.inner_text()))
    if "сумму скидки/наценки" in options:
        discounted = row_with("Сумма со скидкой/наценкой")
        case.check("Chegirma va ustamadan keyingi jami", total, parse_amount(discounted.last.inner_text()))


def run_invoice_four(case, product_code):
    """1. USD qoralama. 2. ID orqali tanlash. 3. Yukxat. 4. Qator va yakuniy summani tekshirish."""
    page, base = case.page, OrderPage(case.page)
    quantity, unit_price = 2, 100
    with allure.step("1. Saqlangan buyurtmaning TTN, mijoz, valyuta, mahsulot kodi va narxini tekshirish"):
        create_price_draft(case, key="invoice", price=unit_price)
        base.form_view(label="Валюта", expect_value="Доллар США")
        row = base.grid(case.product, case.price_type, "Основной склад")
        expect(row.locator('[data-smt-col-key="product_code"]')).to_have_text(product_code)
    with allure.step("2. Buyurtmani ID bo‘yicha tanlash va 4-sonli yukxat sozlamalarini o‘qish"):
        select_saved_order(case, case.workflow["invoice"], "Заказы")
        base.click(name="Накладные", exact=True)
        item = page.get_by_role("menuitem", name=INVOICE, exact=True)
        options = _invoice_options(case, base, item)
    with allure.step("3. 4-sonli yukxatni HTML oynasida ochish"):
        base.click(name="Накладные", exact=True)
        with page.expect_popup() as popup:
            base.click(name=INVOICE, role="menuitem", exact=True)
        report = popup.value
    try:
        with allure.step("4. Yukxatning TTN, mahsulot, miqdor, summa va qo‘shimcha ustunlarini tekshirish"):
            _check_invoice(case, report, options, product_code, quantity, unit_price)
            allure.attach(report.screenshot(full_page=True), "Order invoice HTML", allure.attachment_type.PNG)
    finally:
        report.close()
