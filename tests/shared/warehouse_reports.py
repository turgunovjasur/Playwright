"""Warehouse quantities and prices from Smartup’s material report."""
from decimal import Decimal

import allure
from playwright.sync_api import expect

from tests.shared.report_exports import dimension, export_rows, records
from utils.base_pages.auto_base_page import AutoBasePage


def material_report(page, *, include_empty=False, base=None):
    base = base or AutoBasePage(page)
    base.navigate_to(tab="Склад", name="Материальный отчет")
    base.expect_page(url="anor/rep/mkw/warehouse_inventories")
    for label in ("Отображать только склады с остатками", "Отображать только с остатками"):
        base.checkbox(label=label, checked=not include_empty)
    return export_rows(page, "Сформировать")


def material_line(rows, warehouse, product):
    index = next(i for i, row in enumerate(rows) if "Название" in row and warehouse in row)
    header, balances, units = rows[index:index + 3]
    start = header.index(warehouse)
    end = next((i for i in range(start + 1, len(header)) if header[i]), len(header))
    matches = [r for r in rows[index + 3:] if r[header.index("Название")] == product]
    if len(matches) != 1:
        raise AssertionError(f"{warehouse}, {product}: hisobotda {len(matches)} qator topildi")
    row = matches[0]
    line = {balances[i]: row[i] for i in range(start, end) if units[i] == "Кол-во"}
    for field in ("Цена", "Дополнительные расходы", "Цена с дополнительным расходом"):
        line[field] = row[header.index(field)]
    return line


def check_report_balances(case, expected, stage, *, base=None):
    rows = material_report(case.page, include_empty=True, base=base)
    for warehouse, stock in expected.items():
        line = material_line(rows, warehouse, case.product)
        actual = {"physical": line["ИТОГО"], "booked": line["Забронировано"],
                  "available": line["Доступный остаток"]}
        case.check(f"{stage} · Материальный отчет · {warehouse}", stock, actual)


def warehouse_movements(case):
    with allure.step(f"Общий отчет по складам · {case.product}"):
        base = AutoBasePage(case.page)
        base.navigate_to(tab="Склад", name="Общий отчет по складам")
        base.expect_page(url="anor/rep/mkw/warehouse_balance/warehouse_balance")
        period_end = case.page.get_by_role("textbox", name="Выберите дату").last.input_value()
        with case.page.expect_popup(timeout=60000) as opened:
            base.click(name="Сформировать", exact=True)
        report = opened.value
        try:
            # Smartup streams the headings before all SKU rows have arrived.
            report.wait_for_load_state("load", timeout=60000)
            expect(report.get_by_text("ИТОГО", exact=True).last).to_be_visible(timeout=60000)
            # Printed HTML uses merged headings. Read the visible cells of each physical row.
            rows = report.locator("tr").evaluate_all(
                "rows => rows.map(row => Array.from(row.cells, c => [c.innerText.trim(), c.colSpan]))")
            header = next(r for r in rows if any(text == "Реализовано" for text, _ in r))
            columns = {}
            index = 0
            for name, span in header:
                columns.setdefault(name, index)  # The first block is the total for all warehouses.
                index += span
            own = [r for r in rows if any(text == case.product for text, _ in r)]
            case.check("Ombor harakatlari hisobotida shu mahsulotning yagona qatori", 1, len(own))
            data = [cell for cell, _ in own[0]]
            case.check("Ombor harakatlari mahsulot IDsi", str(case.baseline["product_id"]),
                       "".join(data[columns["ИД"]].split()))
            return {key: data[col] for key, col in columns.items()}, period_end
        finally:
            report.close()


def check_dispatch(case, *, in_transit, sold):
    check_movement_totals(case, {"Заказы в пути": in_transit, "Реализовано": sold})


def check_movement_totals(case, expected):
    data, period_end = warehouse_movements(case)
    values = {}
    for field in expected:
        key = f"Остаток на {period_end}" if field == "Остаток на конец" else field
        values[field] = Decimal("".join(data[key].split()).replace(",", ".") or "0")
    case.check("Общий отчет по складам · omborlar bo‘yicha jami", expected, values)


def check_writeoff_report(case, *, quantity=2, identity=None):
    with allure.step("Hisobdan chiqarish hujjatining mahsuloti va miqdori"):
        base = AutoBasePage(case.page)
        base.navigate_to(tab="Склад", name="Конструктор отчетов по списанию")
        base.expect_page(url="anor/rep/mbi/mkw/writeoff")
        for field in ("Списание", "ТМЦ"):
            dimension(base, field)
        rows = records(export_rows(case.page, "EXCEL"), ("ИД списания", "ИД ТМЦ", "Кол-во"))
        own = [r for r in rows if str(r["ИД ТМЦ"]) == str(case.baseline["product_id"])]
        case.check("Guruh mahsuloti bo‘yicha hisobdan chiqarish", [quantity], [r["Кол-во"] for r in own])
        if identity is not None:
            case.check("Hisobotdagi chiqim ID", identity, str(own[0]["ИД списания"]))
        case.check("Ombor hisobdan chiqarish hujjati IDsi", True, str(own[0]["ИД списания"]).isdigit())
        allure.attach(str(own[0]["ИД списания"]), "Ombordagi hisobdan chiqarish IDsi")


def check_internal_transfer_report(case, source, destination, movement_id, *, quantity=3):
    with allure.step(f"Ichki ko‘chirish hisoboti · {movement_id}"):
        base = AutoBasePage(case.page)
        base.navigate_to(tab="Склад", name="Конструктор отчетов по внутр. перемещениям")
        base.expect_page(url="anor/rep/mbi/mkw/movement")
        for field in ("Внутреннее перемещение", "Со склада", "На склад", "ТМЦ", "Статус"):
            dimension(base, field)
        rows = export_rows(case.page, "EXCEL")
        # Smartup exports both warehouse dimensions with the same heading.
        header = ("ИД перемещения", "Склад", "Склад", "ИД ТМЦ", "Статус", "Кол-во")
        start = rows.index(header)
        actual = [r for r in rows[start + 1:] if str(r[0]) == movement_id]
        case.check("Ko‘chirish IDsi, ikkala ombor, mahsulot, status va miqdor",
                   [(movement_id, source, destination, str(case.baseline["product_id"]), "Завершено", quantity)], actual)
