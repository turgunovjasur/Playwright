"""Read the supplier's own balances and apply advances only to that supplier."""
from decimal import Decimal

import allure
from playwright.sync_api import expect

from scripts.meros_profile import is_meros
from tests.regression.test_orders.helpers.flows.settlement import _columns
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.regression.test_purchases.flows.receipts import guard_submit


def check_accounts(case, supplier, *, debt, advance):
    base = OrderPage(case.page)
    with allure.step("Yetkazib beruvchining qarzi va avansini tekshirish"):
        base.navigate_to(tab="Склад", name="Поставщики")
        base.expect_page(heading="Поставщики", url="supplier_list")
        cols = _columns(case.page, {"name": "Название", "debt": "Сумма по дебету",
                                    "advance": "Сумма предоплаты"})
        base.grid_controller(search=supplier)
        row = base.grid(supplier)
        expect(base.grid_cell(row, cols["name"])).to_have_text(supplier)
        for field, expected in (("debt", debt), ("advance", advance)):
            raw = base.grid_cell(row, cols[field], return_value=True, remove_spaces=True)
            case.check(field, expected, Decimal((raw or "0").replace(",", ".")))


def apply_advance(case, supplier, reference):
    base = OrderPage(case.page)
    with allure.step("Faqat shu yetkazib beruvchining avansini qarzga yopish"):
        base.navigate_to(tab="Склад", name="Взаиморасчеты с поставщиками")
        base.expect_page(heading="Взаиморасчеты с поставщиками", url="offset_list")
        base.grid_controller(search=supplier)
        base.grid(supplier, "Узбекский сум", checkbox="row")
        base.click(name="Взаиморасчет 1", exact=True)
        dialog = case.page.get_by_role("dialog")
        if is_meros(case.page.url):
            # Meros 6010 records the purchase without a payment type. The cashout has one.
            base.checkbox(label="по типу оплаты", checked=False, root=dialog)
        guard_submit("offset_" + reference, reference)
        base.click(name="Подтвердить", exact=True, root=dialog)
        expect(dialog).to_be_hidden()
