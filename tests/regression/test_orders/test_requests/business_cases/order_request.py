"""SCN-037 · Заявки на заказ → Заказы → Отчет по заявкам."""
import allure

from tests.regression.helpers.retry.checkpoints import value
from tests.regression.test_orders.helpers.flows.settlement import _columns
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.shared.report_exports import export_rows, records


def request_to_order(case):
    base = OrderPage(case.page)
    base.navigate_to(tab="Продажа", name="Заявки на заказ")
    base.expect_page(heading="Заявки на заказ", url="order_request_list")
    request_id = value("request_id")
    if not value("request_submitted"):
        with allure.step("Mijozdan 2 dona mahsulot uchun ariza olish"):
            base.click(name="Создать", exact=True)
            base.expect_page(heading="Заявка (создания)", url="order_request")
            base.b_input(label="Рабочая зона", expect_value=case.room)
            base.b_input(label="Штат", expect_value=case.staff)
            base.b_input(label="Клиент", value=case.client, lookup_route="order_request+add:persons")
            base.click(name="Далее", exact=True)
            base.b_input(label="ТМЦ", value=case.product, option_contains=("Основной склад", case.price_type))
            base.input(label="Кол-во запроса", value="2", press_tab=True)
            base.click(name="Далее", exact=True)
            base.input(label="Номер заявки", value=case.reference)
            base.b_input(label="Тип оплаты", value="Наличные деньги")
            value("request_submitted", True)
            base.click(name="Сохранить", exact=True)
            base.confirm_biruni("Сохранить?")
            base.expect_page(heading="Заявки на заказ", url="order_request_list")
    if not request_id:
        number = _columns(case.page, {"number": "Номер заявки"})["number"]
        row = base.grid(case.reference, case.client, "Новый")
        base.grid_cell(row, number).click()
        base.click(name="Просмотр", exact=True)
        base.expect_page(heading="Заявка (просмотр)", url="order_request")
        base.form_view(label="Номер заявки", expect_value=case.reference)
        request_id = base.form_view(label="ИД", return_value=True)
        value("request_id", request_id)
        base.click(name="Закрыть", exact=True)
        base.expect_page(heading="Заявки на заказ", url="order_request_list")

    if not value("finish_submitted"):
        with allure.step(f"Ariza {request_id} dan bitta buyurtma yaratish"):
            if not value("conversion_submitted"):
                base.grid(case.reference, case.client, "Новый", checkbox="row")
                base.click(name="Создать заказ", exact=True)
                value("conversion_submitted", True)
                base.confirm_biruni("Создать заказы по выбранным заявкам (1)?")
            base.grid(case.reference, case.client, "В процессе", checkbox="row")
            base.click(name="Изменить статус", exact=True)
            base.click(locator=case.page.get_by_role("menuitem", name="Завершен 1", exact=True))
            value("finish_submitted", True)
            base.confirm_biruni("Изменить статус на Завершен для 1 заявок?")

    with allure.step(f"Yakunlangan ariza {request_id} va buyurtmani hisobotda solishtirish"):
        base.navigate_to(tab="Продажа", name="Отчет по заявкам")
        base.expect_page(heading="Отчет по заявкам", url="order_request_report")
        fields = ("ID Заявки", "ID Заказа", "Рабочая зона", "Клиент", "ТМЦ", "Количество по заявке",
                  "Количество по Заказу", "Статус заявки", "Статус заказа")
        data = records(export_rows(case.page, "EXCEL"), fields)
        own = [r for r in data if r["ID Заявки"] == int(request_id)]
        case.check("Yakunlangan arizaning yagona buyurtma qatori", 1, len(own))
        row = own[0]
        case.check("Ish zonasi, mijoz, mahsulot, ikkala miqdor va statuslar",
                   [case.room, case.client, case.product, 2, 2, "Завершен", "Новый"],
                   [row[field] for field in fields[2:]])
        order_id = str(int(row["ID Заказа"]))
        base.open_route("trade/tdeal/order/order_view?deal_id=" + order_id, heading="Заказ / Просмотр")
        base.form_view(label="ИД заказа", expect_value=order_id)
        base.form_view(label="Клиент", expect_value=case.client)
        base.form_view(label="Сумма заказа", expect_value="14000", remove_spaces=True)
        base.form_view(label="Статус", expect_value="Новый")
        base.grid(case.product, "Основной склад", case.price_type)
        case.remember_order(order_id)
