"""Compare the order’s own product lines against the sales report, including drafts."""
import allure

from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.shared.report_exports import dimension, export_rows, records


def check_order_report(case, order_id, expected):
    with allure.step(f"Savdo hisoboti · buyurtma {order_id}"):
        base = OrderPage(case.page)
        base.navigate_to(tab="Продажа", name="Конструктор отчётов по продажам")
        base.expect_page(url="trade/rep/mbi/tdeal/order")
        # Removing the default archive filter includes new orders and drafts.
        dimension(base, "Статус", "Фильтр")
        dimension(base, "Заказ")
        dimension(base, "ТМЦ")
        dimension(base, "Количество заказа", "Значение")
        fields = ("ИД заказа", "ТМЦ", "Количество заказа", "Сумма со скидкой/наценкой")
        data = records(export_rows(case.page, "Excel"), fields)
        # The XLSX represents a free bonus with an empty amount cell.
        own = [(r["ТМЦ"], r["Количество заказа"], r["Сумма со скидкой/наценкой"] or 0)
               for r in data if str(r["ИД заказа"]) == str(order_id)]
        case.check("Buyurtmaning barcha qatorlari, miqdorlari va yakuniy summalari",
                   sorted(expected), sorted(own))


def check_return_report(case, order_id, return_id, *, sold, returned, price):
    with allure.step(f"Savdo hisoboti · sotuv {order_id} va qaytarish {return_id}"):
        base = OrderPage(case.page)
        base.navigate_to(tab="Продажа", name="Конструктор отчётов по продажам")
        base.expect_page(url="trade/rep/mbi/tdeal/order")
        dimension(base, "Заказ")
        dimension(base, "ТМЦ")
        dimension(base, "Количество продажи", "Значение")
        dimension(base, "Количество возврата", "Значение")
        fields = ("ИД заказа", "ТМЦ", "Количество продажи", "Количество возврата", "Сумма со скидкой/наценкой")
        data = records(export_rows(case.page, "Excel"), fields)
        for identity, quantity, refund in ((order_id, sold, 0), (return_id, -returned, returned)):
            lines = [(r["ТМЦ"], r["Количество продажи"], r["Количество возврата"] or 0,
                      r["Сумма со скидкой/наценкой"]) for r in data if str(r["ИД заказа"]) == str(identity)]
            case.check(f"Hujjat {identity}: mahsulot, sotuv, qaytarish va summa",
                       [(case.product, quantity, refund, quantity * price)], lines)
