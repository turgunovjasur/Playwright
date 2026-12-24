"""Read the supplier's own balances and apply advances only to that supplier."""

import allure
from playwright.sync_api import expect

from tests.shared.navigation import open_suppliers
from tests.shared.amounts import parse_amount
from tests.shared.grid_columns import grid_columns
from tests.test_orders.helpers.navigation import OrderPage
from tests.test_purchases.flows.receipts import guard_submit, lookup_prefill


def check_accounts(case, supplier, *, debt, advance):
    base = OrderPage(case.page)
    with allure.step("Yetkazib beruvchining qarzi va avansini tekshirish"):
        open_suppliers(base)
        cols = grid_columns(case.page, {"name": "Название", "debt": "Сумма по дебету",
                                    "advance": "Сумма предоплаты"})
        base.grid_controller(search=supplier)
        row = base.grid(supplier)
        expect(base.grid_cell(row, cols["name"])).to_have_text(supplier)
        for field, expected in (("debt", debt), ("advance", advance)):
            raw = base.grid_cell(row, cols[field], return_value=True, remove_spaces=True)
            case.check(field, expected, parse_amount(raw or "0"))


def apply_advance(case, supplier, reference):
    base = OrderPage(case.page)
    with allure.step("Faqat shu yetkazib beruvchining avansini qarzga yopish"):
        base.navigate_to(tab="Склад", name="Взаиморасчеты с поставщиками")
        base.expect_page(heading="Взаиморасчеты с поставщиками", url="offset_list")
        base.grid_controller(search=supplier)
        base.grid(supplier, "Узбекский сум", checkbox="row")
        base.click(name="Взаиморасчет 1", exact=True)
        dialog = case.page.get_by_role("dialog")
        guard_submit("offset_" + reference, reference)
        with lookup_prefill(case.page, "/anor/mkw/purchase/offset/offset_list$offset") as submitted:
            base.click(name="Подтвердить", exact=True, root=dialog)
        if not submitted.value.ok:
            raise AssertionError(f"Yetkazib beruvchi avansini yopish HTTP {submitted.value.status}")
        expect(dialog).to_be_hidden()
