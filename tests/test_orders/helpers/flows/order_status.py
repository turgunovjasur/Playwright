"""Own orderni exact ID bilan bekor qilish va saved statusini tekshirish."""
import allure
from playwright.sync_api import expect
from tests.runners.helpers.retry.reconcile import allow_absent_ui_write, is_retry
from tests.test_orders.helpers.flows.mixed_units import open_saved, select_saved_order
from tests.test_orders.helpers.flows.order import include_request_orders
from tests.test_orders.helpers.flows.settlement import search_order_by_id
from tests.test_orders.helpers.navigation import OrderPage


def cancel_order(page, *, order_id, client, amount, from_request=False):
    """List → exact order → cancel reason → cancelled list → same View."""
    base = OrderPage(page)
    if is_retry():
        with allure.step("Retry: oldingi bekor qilish saqlanganini tekshirish"):
            base.open_route("trade/tdeal/order/order_view?deal_id=" + str(order_id), heading="Заказ / Просмотр")
            base.form_view(label="ИД заказа", expect_value=str(order_id))
            base.form_view(label="Клиент", expect_value=client)
            base.form_view(label="Сумма заказа", expect_value=amount, remove_spaces=True)
            if base.form_view(label="Статус", return_value=True).strip() == "Отменен":
                return
            allow_absent_ui_write("trade/tdeal/order/order_list:change_status", identity={"deal_id": str(order_id)})
    with allure.step("6 - Bekor qilish uchun aynan own orderni ID bilan topish"):
        base.navigate_to(tab="Продажа", name="Заказы")
        base.expect_page(heading="Заказы", url="order_list")
        if from_request:
            include_request_orders(base)
        id_col = search_order_by_id(page, order_id)["id"]
        row = base.grid(order_id)
        expect(base.grid_cell(row, id_col)).to_have_text(order_id)
    with allure.step("7 - Orderni bekor qilish sababini tanlash oynasini ochish"):
        base.click(name="Изменить статус", exact=True, root=row)
        base.click(name="Отменен", role="menuitem", exact=True)
        dialog = page.get_by_role("dialog").filter(has=page.get_by_role("heading", name=f"Отмена заказа: {client}", exact=True))
        expect(dialog).to_have_count(1)
        expect(dialog).to_be_visible()
    with allure.step("8 - Клиент отменил sababi bilan own orderni bekor qilish"):
        base.click(name="Клиент отменил", exact=True, root=dialog)
        base.click(name="Изменить", exact=True, root=dialog)
        expect(dialog).not_to_be_visible()
        base.expect_page(heading="Заказы", url="order_list")
        search_order_by_id(page, order_id)
        base.grid(state="empty")
    with allure.step("9 - Bekor qilingan orderlar ro'yxatidan aynan shu IDni topish"):
        base.navigate_to(tab="Продажа", name="Отмененные заказы")
        # Route 1420-two-wh-cancel-list-retained.txt birinchi satrida tasdiqlangan.
        base.expect_page(heading="Отмененные заказы", url="order_cancelled_list")
        if from_request:
            include_request_orders(base)
        id_col = search_order_by_id(page, order_id)["id"]
        row = base.grid(order_id, click=True)
        expect(base.grid_cell(row, id_col)).to_have_text(order_id)
    with allure.step("10 - Bekor qilingan order viewida ID, klient, summa va status"):
        base.click(name="Просмотр", exact=True)
        base.expect_page(heading="Заказ / Просмотр", url="order_view")
        base.form_view(label="ИД заказа", expect_value=order_id)
        base.form_view(label="Клиент", expect_value=client)
        base.form_view(label="Статус", expect_value="Отменен")
        base.form_view(label="Сумма заказа", expect_value=amount, remove_spaces=True)


def restore_order(case, order, *, amount, current="Отменен"):
    """Avval shu IDni tekshirish, keyin tegishli ro‘yxatdan bir marta tiklash."""
    target, list_name, endpoint = {
        "Отменен": ("Черновик", "Отмененные заказы", "trade/tdeal/order/order_cancelled_list$change_status"),
        "Архив": ("Доставлен", "Архив заказов", "trade/tdeal/order/order_history_list:change_status"),
    }[current]
    base = OrderPage(case.page)
    base.open_route("trade/tdeal/order/order_view?deal_id=" + order["id"], heading="Заказ / Просмотр")
    base.form_view(label="ИД заказа", expect_value=order["id"])
    base.form_view(label="Номер ТТН", expect_value=order["reference"])
    saved_status = base.form_view(label="Статус", return_value=True).strip()
    if not (is_retry() and saved_status == target):
        case.check("Tiklashdan oldingi status", current, saved_status)
        select_saved_order(case, order, list_name)
        if is_retry():
            allow_absent_ui_write(endpoint, identity={"deal_id": order["id"]})
        base.click(name="Восстановить", exact=True)
        base.confirm_biruni("Восстановить заказ?")
        base.grid(state="empty")
    open_saved(case, order, status=target).form_view(label="Сумма заказа", expect_value=str(amount), remove_spaces=True)
