"""Abgular 1555–1556. Saqlangan KG qatorining tahrir tarixi."""
from decimal import Decimal

import allure
from playwright.sync_api import expect

from tests.shared.amounts import parse_amount
from tests.shared.grid_columns import column_index, grid_labels
from tests.test_orders.helpers.flows.mixed_units import open_saved


def run_line_history(case):
    """1. Zakaz tahriri «Основное»ga yozilganini tekshirish.
    2. Shu mahsulotni «ТМЦ»dan topish. 3. Eski va yangi qiymatlarni solishtirish.
    """
    page = case.page
    order = case.workflow["fractional_order"]
    with allure.step(f"1 - {order['id']} zakazda «Основное»ga 2 250 so‘m yozilganini tekshirish"):
        base = open_saved(case, order)
        history = "История изменений"
        if page.get_by_role("tab", name=history, exact=True).is_visible():
            base.tab(name=history)
        else:
            base.click(role="tab", name="Ещё", exact=True)
            base.click(role="menuitem", name=history, exact=True)
        base.tab(name="Основное")
        base.wait_for_loader()
        main_grid = page.locator("smt-data-table:visible")
        edited = base.grid("2 250", "Обновлен", "Черновик", root=main_grid)
        amount = base.grid_cell(edited, column_index(grid_labels(main_grid), "Сумма"), return_value=True)
        case.check(f"{order['id']} · Основное · Сумма", Decimal("2250"), parse_amount(amount))
    with allure.step("2 - «ТМЦ»da tahrirlangan mahsulotning tarixini ochish"):
        base.tab(name="ТМЦ")
        base.wait_for_loader()
        rows = page.locator(".smt-data-row:visible").filter(has=page.get_by_text(case.product, exact=True))
        updated = rows.filter(has=page.get_by_text("Обновлен", exact=True))
        expect(
            updated, f"{order['id']} zakazda «Основное»da 2 250 so‘m bor. "
            f"«ТМЦ»da {case.product} uchun bitta «Обновлен» qatori kutilgan",
        ).to_have_count(1)
        base.click(locator=updated)
        base.click(name="Детали истории изменений", exact=True)
        base.expect_page(heading="История изменений заказа", root=page.locator("body"))  # navigation: same-url - read-only history dialog
        detail = page.locator("main:visible").last
        base.tab(name="ТМЦ", root=detail)
        base.wait_for_loader()
    with allure.step("3 - «Количество продажи», chegirma va qator summasining eski va yangi qiymatlarini tekshirish"):
        grid = detail.locator("smt-data-table:visible")
        expect(grid.get_by_text("Количество продажи", exact=True)).to_be_visible()
        labels = grid_labels(grid)
        field_index = column_index(labels, "Поле")
        old_index = column_index(labels, "Старое значение")
        new_index = column_index(labels, "Новое значение")
        for field, old, new in (
            ("Количество продажи", "1.25", "2.5"),
            ("Сумма переоценки", "-125", "-250"),
            ("Общая сумма", "1125", "2250"),
        ):
            row = grid.locator(".smt-data-row").filter(has=page.get_by_text(field, exact=True))
            expect(row).to_have_count(1)
            base.grid_cell(row, field_index, expect_value=field)
            for index, value in ((old_index, old), (new_index, new)):
                actual = base.grid_cell(row, index, return_value=True)
                case.check(
                    f"{order['id']} · {field} · {labels[index]}", Decimal(value),
                    parse_amount(actual) if actual.strip() else "bo‘sh",
                )
