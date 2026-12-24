"""Price type setup shared by the UZS and USD cases."""

import re

import allure

from tests.shared.navigation import open_price_types
from tests.shared.list_search import find_list_record
from utils.base_pages.auto_base_page import AutoBasePage
from utils.helper_utils import query_int_from_url


def ensure_price_type(page, *, price_type_code, price_type_name, room_name, currency):
    base = AutoBasePage(page)
    with allure.step("2 - Narxlar ro'yxatiga o'tish"):
        open_price_types(base)

    existing = find_list_record(base, "price_type_list", "name", price_type_name)
    if existing is None:
        with allure.step("3 - Yangi narx turi formasini to'ldirish"):
            base.click(name="Создать")
            base.expect_page(heading="Цена (создание)", url=re.compile(r"anor/mkr/price_type(?:\+|%2[bB])add(?:[?#]|$)"))
            base.input(label="Код", value=price_type_code)
            base.input(label="Название", value=price_type_name)
            base.multiselect(label="Рабочие зоны", value=room_name)
            base.b_input(label="Валюта", value=currency, clear=True)
            base.radio(label="Цена продажи", expect_checked=True)

        with allure.step("4 - Saqlash va ro'yxatda tekshirish"):
            base.click(name="Сохранить", exact=True)
            base.expect_page(heading="Цены", url="anor/mkr/price_type_list")

    with allure.step("Ro‘yxatdagi yozuvni tekshirish"):
        base.grid_controller(search=price_type_name)
        base.grid(price_type_name, click=True)


def view_price_type(page, name, code):
    base = AutoBasePage(page)
    base.click(name="Просмотр", exact=True)
    base.expect_page(heading="Цена (просмотр)", url="price_type_view?price_type_id=")
    base.text(name, code, "Активный", include_input_values=True)
    return query_int_from_url(page.url, "price_type_id")


def close_price_type(page):
    base = AutoBasePage(page)
    base.click(name="Закрыть", exact=True)
    base.expect_page(heading="Цены", url="price_type_list")
