"""UI exports used to reconcile a purchase and its warehouse postings."""
import allure

from tests.shared.settlement_reports import check_client_turnover
from tests.shared.list_search import find_list_record
from tests.shared.report_exports import dimension, export_rows, records
from tests.shared.warehouse_reports import material_line, material_report, warehouse_movements
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.regression.test_purchases.flows.receipts import WAREHOUSE


def check_receipt_report(case, purchase, expected, *, expense=None):
    with allure.step(f"Kirim hisoboti · xarid {purchase}"):
        base = OrderPage(case.page)
        base.navigate_to(tab="Склад", name="Конструктор отчетов по поступлениям")
        base.expect_page(url="anor/rep/mbi/mkw/input")
        for field in ("Закупка", "Оприходование", "ТМЦ"):
            dimension(base, field)
        dimension(base, "Кол-во", "Значение")
        if expense is not None:
            dimension(base, "Сумма доп.расхода", "Значение")
        for field, number in (("Закупка", "Номер закупки"), ("Оприходование", "Номер")):
            base.click(name=f"Настройка поля {field}", exact=True)
            base.click(locator=case.page.get_by_text(number, exact=True).filter(visible=True))
            base.click(name="Применить настройки", exact=True)
        rows = records(export_rows(case.page, "EXCEL"),
                       ("ИД закупки", "Номер закупки", "ИД прихода", "Номер", "ИД ТМЦ", "Кол-во", "Сумма"))
        posted = [r for r in rows if str(r["Номер закупки"]) == purchase]
        case.check("Xaridning kirim hujjatlari soni", len(expected), len(posted))
        if expense is not None:
            case.check("Kirim hisobotidagi qo‘shimcha xarajat", [expense], [r["Сумма доп.расхода"] for r in posted])
        ids = [r["ИД прихода"] for r in posted]
        case.check("Har bir kirimda alohida ID bor", True, all(ids) and len(set(ids)) == len(expected))
        actual = sorted((str(r["Номер"]), str(r["ИД ТМЦ"]), r["Кол-во"], r["Сумма"]) for r in posted)
        wanted = sorted((number, str(case.baseline["product_id"]), qty, amount) for number, qty, amount in expected)
        case.check("Kirim raqami, mahsulot IDsi, miqdor va summa", wanted, actual)
        purchase_ids = {str(r["ИД закупки"]) for r in posted}
        case.check("Kirimlar bitta xaridga bog‘langan", 1, len(purchase_ids))
        allure.attach(str([(r["ИД прихода"], r["Номер"]) for r in posted]), "Kirim IDlari va raqamlari")
        return {"purchase_id": purchase_ids.pop(), "receipt_ids": ids}


def check_material_report(case, quantity, *, expense=None):
    with allure.step(f"Материальный отчет · {WAREHOUSE} · {case.product}"):
        line = material_line(material_report(case.page), WAREHOUSE, case.product)
        expected = {"ИТОГО": quantity, "Забронировано": 0, "Доступный остаток": quantity}
        case.check("Jami, band va erkin miqdor", expected, {k: line[k] for k in expected})
        if expense is not None:
            prices = ["Цена", "Дополнительные расходы", "Цена с дополнительным расходом"]
            case.check("Birlik uchun narx, xarajat va tannarx", [5000, expense, 5000 + expense],
                       [line[k] for k in prices])
            case.check("Partiyaning yakuniy qiymati", quantity * (5000 + expense),
                       line["ИТОГО"] * line[prices[-1]])


def check_supply_reports(case, request_id, purchase_id):
    base = OrderPage(case.page)
    with allure.step("Xarid so‘rovi hisoboti · joriy test mahsuloti"):
        base.navigate_to(tab="Склад", name="Конструктор отчетов по запросам на закуп")
        base.expect_page(url="anor/rep/mbi/mkw/purchase_request")
        dimension(base, "Запрос")
        dimension(base, "ТМЦ")
        rows = records(export_rows(case.page, "EXCEL"), ("ТМЦ(ИД)", "Запрос(ИД)", "Кол-во"))
        own = [(str(r["ТМЦ(ИД)"]), r["Кол-во"]) for r in rows if str(r["Запрос(ИД)"]) == request_id]
        case.check(f"Saqlangan {request_id} so‘rovining mahsuloti va miqdori",
                   [(str(case.baseline["product_id"]), 3)], own)

    check_purchase_report(case, purchase_id, 3, 15000)


def check_purchase_report(case, purchase_id, quantity, amount):
    base = OrderPage(case.page)
    with allure.step(f"Xarid hisoboti · ID {purchase_id}"):
        base.navigate_to(tab="Склад", name="Конструктор отчетов по закупкам")
        base.expect_page(url="anor/rep/mbi/mkw/purchase")
        dimension(base, "Закупка", "по строке")
        dimension(base, "ТМЦ", "по строке")
        dimension(base, "Кол-во", "по значению")
        rows = records(export_rows(case.page, "EXCEL"), ("ИД ТМЦ", "ИД закупки", "Сумма до переоценки", "Кол-во"))
        own = [(str(r["ИД ТМЦ"]), r["Кол-во"], r["Сумма до переоценки"]) for r in rows
               if str(r["ИД закупки"]) == purchase_id]
        case.check("Xarid hisoboti, mahsulot, miqdor va qiymat", [(str(case.baseline["product_id"]), quantity, amount)], own)


def check_sale_reports(case, order_id):
    base = OrderPage(case.page)
    with allure.step(f"Sotuv hisoboti · buyurtma {order_id}"):
        base.navigate_to(tab="Продажа", name="Конструктор отчётов по продажам")
        base.expect_page(url="trade/rep/mbi/tdeal/order")
        dimension(base, "Заказ")
        dimension(base, "ТМЦ")
        dimension(base, "Количество продажи", "Значение")
        rows = records(export_rows(case.page, "Excel"),
                       ("ИД заказа", "ТМЦ", "Сумма со скидкой/наценкой", "Количество продажи"))
        own = [(r["ТМЦ"], r["Количество продажи"], r["Сумма со скидкой/наценкой"])
               for r in rows if str(r["ИД заказа"]) == order_id]
        case.check("Arxivdagi aynan shu sotuv", [(case.product, 2, 14000)], own)
    check_client_turnover(case, -14000)
    check_warehouse_movements(case)


def check_warehouse_movements(case):
    data, period_end = warehouse_movements(case)
    fields = ("Поступления ТМЦ на склад", "Реализовано", f"Остаток на {period_end}")
    case.check("Kirim, sotildi, qoldi", ["3", "2", "1"], [data[key] for key in fields])


def supplier_purchase_id(case, supplier, number):
    base = OrderPage(case.page)
    base.navigate_to(tab="Склад", name="Закупки")
    base.expect_page(heading="Закупки", url="purchase_list")
    record = find_list_record(base, "purchase_list", "supplier_name", supplier, setting_label="Поставщик",
                              also_match={"purchase_number": number})
    case.check("Dalolatnoma uchun xarid ro‘yxatdan topildi", True, bool(record))
    return str(record["purchase_id"])
