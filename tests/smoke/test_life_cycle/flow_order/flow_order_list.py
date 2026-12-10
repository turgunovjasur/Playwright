import re

import allure
from playwright.sync_api import expect
from utils.base_pages.auto_base_page import AutoBasePage

ORDER_VIEW_BUTTON_NAME = re.compile(r"^Просмотр(?:еть)?$")

# ----------------------------------------------------------------------------------------------------------------------

def flow_order_list(page, add=False, find_row=None, search=True, view=False, edit=False, status=None, *, order_id=None):
    base = AutoBasePage(page)
    base.expect_page(heading="Заказы", url="order_list")
    row = None

    if order_id is not None:
        order_id = str(order_id)
        if not order_id.isdigit() or (find_row is not None and str(find_row) != order_id):
            raise ValueError("Aynan bitta raqamli order_id bo‘yicha qidiring")
        find_row = order_id
    if (view or edit or status) and not find_row:
        raise ValueError("flow_order_list(): view/edit/status uchun find_row berilishi kerak")

    if add:
        with allure.step("Order List: 'Создать' button click"):
            page.get_by_role("button", name="Создать", exact=True).click()

    if find_row:
        with allure.step(f"Order List: find_row -> '{find_row}'"):
            if status or order_id is not None:
                id_column = base.grid_setting(menu_name="Настройка таблицы", field_name="ИД заказа",
                                              search_name="ИД заказа" if order_id is not None else None)
            if search:
                base.grid_controller(search=find_row)
            row = base.grid(find_row, click=not status)
            if order_id is not None:
                expect(base.grid_cell(row, id_column)).to_have_text(order_id)
            elif status:
                order_id = base.grid_cell(row, id_column, return_value=True).strip()
                if not order_id.isdigit():
                    raise AssertionError(f"Tanlangan qatorning order IDsi raqam emas: {order_id!r}")

    if view:
        with allure.step("Order List: 'Просмотр' button click"):
            row.get_by_role("button", name=ORDER_VIEW_BUTTON_NAME).click()

    if edit:
        with allure.step("Order List: 'Редактировать' button click"):
            row.get_by_role("button", name="Редактировать", exact=True).click()

    if status:
        with allure.step(f"Buyurtma {order_id}: {status} statusiga o'tkazish"):
            base.click(name="Изменить статус", exact=True, root=row)
            help_dialog = page.get_by_role("dialog", name="Status")
            if help_dialog.is_visible():
                base.click(name="Больше не показывать", root=help_dialog)
            option = page.get_by_role("menuitem", name=status, exact=True).or_(
                page.get_by_role("link", name=status, exact=True)
            ).filter(visible=True)
            expect(option).to_have_count(1)
            base.click(locator=option)
            base.confirm_biruni(f"Изменить статус на {status}?")
            base.wait_for_loader()
        with allure.step(f"Buyurtma {order_id}: kartadan saqlangan statusni o'qish"):
            base.open_route(f"trade/tdeal/order/order_view?deal_id={order_id}", heading="Заказ / Просмотр")
            base.form_view(label="ИД заказа", expect_value=order_id)
            base.form_view(label="Статус", expect_value=status)
        with allure.step("Buyurtmalar ro'yxatiga qaytish"):
            base.navigate_to(tab="Продажа", name="Заказы")
            base.expect_page(heading="Заказы", url="order_list")

def flow_order_list_grid_setting(page, colum_name, search_name):
    base = AutoBasePage(page)
    base.expect_page(heading="Заказы", url="order_list")
    base.grid_setting(menu_name="Настройка таблицы", field_name=colum_name, search_name=search_name)

# ----------------------------------------------------------------------------------------------------------------------
