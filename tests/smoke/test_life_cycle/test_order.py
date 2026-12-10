import re
from uuid import uuid4

import allure
from playwright.sync_api import expect

from tests.smoke.flows.flow_authorization import authorization
from tests.smoke.test_life_cycle.flow_order.flow_order_list import (
    flow_order_list,
    flow_order_list_grid_setting,
)
from tests.smoke.test_life_cycle.flow_order.order_business import open_new_order, save_order_by_reference
from utils.base_pages.auto_base_page import AutoBasePage
from utils.data_store import save_data

pytestmark = [allure.epic("Smoke"), allure.feature("Life Cycle"), allure.story("Order")]


def run_order_basic(page, code):
    """1. Oddiy Order yarating. 2. Yagona TTN bilan IDni toping.
    3. TTNni o'zgartiring va aynan shu ID kartasini qayta ochib tekshiring.
    4. Har statusdan keyin aynan shu hujjat kartasini qayta o'qing.
    """
    base = AutoBasePage(page)
    room = f"room-pw{code}"
    staff = f"robot-pw{code}"
    client = f"natural_client-pw{code}"
    product = f"product-pw{code}"
    price_type = f"Price Type UZB-pw{code}"
    token = uuid4().hex[:16]
    reference = f"LC-{token}"
    edited_reference = f"LE-{token}"
    authorization(page, who="user", code=code)

    open_new_order(page)
    with allure.step("Avtomatik to'lgan sana, ish zonasi, shtat va mijoz"):
        today = base.date()
        deal_time = base.input(label="Дата заказа", expect_value=re.compile(rf"^{re.escape(today)} \d{{2}}:\d{{2}}$"),
                               return_value=True).strip()
        base.input(label="Дата отгрузки", expect_value=today)
        base.b_input(label="Рабочая зона", expect_value=room)
        base.b_input(label="Штат", expect_value=staff)
        base.b_input(label="Клиент", expect_value=client)
        base.click(name="Далее", exact=True)
    with allure.step("Bitta mahsulotni asosiy ombordan qo'shish"):
        base.b_input(label="Название", value=product, option_contains=(price_type, "Основной склад"))
        goods_row = page.locator("smt-table:visible .smt-data-row").filter(has=page.get_by_text(price_type, exact=True))
        expect(goods_row).to_have_count(1)
        base.text("Основной склад", root=goods_row)
        quantity_input = goods_row.locator("[data-smt-col-key=quantity] input")
        base.input(locator=quantity_input, value="1", expect_value="1", press_tab=True)
        base.click(name="Далее", exact=True)
    with allure.step("Jami 7 000 so'mni tekshirib, noyob TTN bilan qoralamani saqlash"):
        base.form_view(label="ИТОГО", expect_value="7000", remove_spaces=True)
        base.form_view(label="Дата заказа", expect_value=deal_time)
        base.form_view(label="Дата отгрузки", expect_value=today)
        base.b_input(label="Тип оплаты", value="Наличные деньги", clear=True)
        base.ui_select(label="Статус", value="Черновик")
        base.input(label="Номер товарно-транспортной накладной", value=reference)
        order_id = save_order_by_reference(page, reference)
    with allure.step(f"Yaratilgan {order_id} kartasidagi qiymatlarni tekshirish"):
        save_data("order_id", order_id)
        for field, expected in (
            ("ИД заказа", order_id), ("Дата заказа", today), ("Дата отгрузки", today),
            ("Статус", "Черновик"), ("Рабочая зона", room), ("Штат", staff),
            ("Клиент", client), ("Тип оплаты", "Наличные деньги"), ("Номер ТТН", reference),
        ):
            base.form_view(label=field, expect_value=expected)
        base.form_view(label="Сумма заказа", expect_value="7000", remove_spaces=True)
    with allure.step(f"Tekshirilgan {order_id} kartasini tahrirlash"):
        base.click(name="Редактировать", exact=True)
        base.expect_page(heading="Заказ (изменение)", url=re.compile(r"order(?:\+|%2[bB])edit(?:[?#]|$)"))
        base.input(label="Дата заказа", expect_value=deal_time)
        base.input(label="Дата отгрузки", expect_value=today)
        base.b_input(label="Рабочая зона", expect_value=room)
        base.b_input(label="Штат", expect_value=staff)
        base.b_input(label="Клиент", expect_value=client)
        base.click(name="Далее", exact=True)
    with allure.step("Saqlangan mahsulot, ombor, narx turi va miqdorni tekshirish"):
        expect(goods_row).to_have_count(1)
        base.b_input(placeholder="Выберите...", root=goods_row, expect_value=product)
        base.input(locator=quantity_input, expect_value="1")
        base.text("Основной склад", root=goods_row)
        base.click(name="Далее", exact=True)
    with allure.step("TTNni o'zgartirib, qoralamani saqlash"):
        base.b_input(label="Тип оплаты", expect_value="Наличные деньги")
        base.ui_select(label="Статус", expect_value="Черновик")
        base.input(label="Номер товарно-транспортной накладной", expect_value=reference)
        base.input(label="Номер товарно-транспортной накладной", value=edited_reference)
        base.form_view(label="ИТОГО", expect_value="7000", remove_spaces=True)
        base.form_view(label="Клиент", expect_value=client)
        base.form_view(label="Рабочая зона", expect_value=room)
        base.form_view(label="Штат", expect_value=staff)
        base.click(name="Сохранить", exact=True)
        base.confirm_biruni("Сохранить?")
        base.expect_page(heading="Заказ / Просмотр", url="order_view")
        base.form_view(label="ИД заказа", expect_value=order_id)
    with allure.step(f"{order_id} kartasini qayta ochib yangi TTN saqlanganini tekshirish"):
        base.open_route(f"trade/tdeal/order/order_view?deal_id={order_id}", heading="Заказ / Просмотр")
        base.form_view(label="ИД заказа", expect_value=order_id)
        base.form_view(label="Номер ТТН", expect_value=edited_reference)
        base.form_view(label="Статус", expect_value="Черновик")
    with allure.step("Buyurtmalar ro'yxatiga qaytish"):
        base.navigate_to(tab="Продажа", name="Заказы")
        base.expect_page(heading="Заказы", url="order_list")
    for status in ("Новый", "В обработке", "В ожидании", "Отгружен", "Доставлен", "Архив"):
        flow_order_list(page, order_id=order_id, status=status)


def run_order_add_column_order_id(page, code):
    with allure.step("Order List: Grid Setting"):
        flow_order_list_grid_setting(page, colum_name="ИД заказа", search_name="ИД заказа")


@allure.title("Order Basic")
def test_order_basic(page, code):
    run_order_basic(page, code)


@allure.title("Order Add Column -> Order Id")
def test_order_add_column_order_id(page, code):
    run_order_add_column_order_id(page, code)
