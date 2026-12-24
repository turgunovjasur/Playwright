"""100 000 xarid summasiga shu mahsulotdan 1 dona bonus beruvchi aksiya yaratish."""

import re
from pathlib import Path

import allure
import pytest

from tests.shared.authorization import authorization
from tests.shared.list_search import find_list_record
from tests.test_action.flow_action.flow_action import fill_action_scope, open_action_create, open_action_list, select_action_product
from utils.base_pages.auto_base_page import AutoBasePage
from utils.data_store import save_data


pytestmark = [
    pytest.mark.ui_group("Action", independent=True),
    allure.epic("Action"),
    allure.feature("Aksiyalar"),
    allure.story("04 - 100 000 summaga 1 dona bonus aksiyasi"),
]

ACTION_DATA_PATH = Path(__file__).resolve().with_name("data_store")

# ----------------------------------------------------------------------------------------------------------------------


def run_amount_bonus(page, code):
    """100 000 xarid summasiga shu mahsulotdan 1 dona bonus beruvchi aksiya yaratish.

    1. Aksiyalar ro'yxatidan yaratish formasini ochish.
    2. Nom, kod, sanalar, ish zonasi, ombor va narx turini belgilash.
    3. Shartlar bosqichiga o'tish.
    4. Обычный shart: setup mahsuloti uchun 100000 chegarasini belgilash.
    5. Кол-во bonusi: setup mahsulotiga 1 dona berish.
    6. Saqlash va ro'yxatga qaytish.
    7. ID ustunini yoqish va saqlangan aksiyani ro'yxatda tekshirish.
    8. Tekshirilgan aksiya ma’lumotlarini saqlash.
    """
    base = AutoBasePage(page)
    action_name = f"action-amount-bonus-pw{code}"
    action_code = f"c_aab_pw{code}"
    product_name = f"product-pw{code}"
    room_name = f"room-pw{code}"
    price_type_name = f"Price Type UZB-pw{code}"
    start_date = base.date()
    end_date = base.date(days=30)

    open_action_list(page)
    existing = find_list_record(base, "action_list", "name", action_name)
    if existing is None:
        with allure.step("1 - Aksiya yaratish formasini ochish"):
            open_action_create(page)

        with allure.step("2 - Aksiyaning asosiy ma'lumotlarini to'ldirish"):
            fill_action_scope(page, name=action_name, action_code=action_code, room=room_name, price_type=price_type_name, start_date=start_date, end_date=end_date)
            base.ui_select(label="Тип акции", value="Сумма")

        with allure.step("3 - Shartlar bosqichiga o'tish"):
            base.click(name="Далее", exact=True)
            base.expect_page(heading="Условия", url=re.compile(r"anor/mcg/action(?:\+|%2[bB])add(?:[?#]|$)"))
            base.ui_select(label="Тип условия", expect_value="Обычный")

        with allure.step("4 - Обычный shart va 100000 chegarasini belgilash"):
            base.checkbox(label="Ассортимент", expect_checked=False)
            base.ui_select(label="Тип условия", value="Обычный")
            select_action_product(page, product_name=product_name, index=0)
            base.input(label="Мин. значение", value="100000")
            base.input(label="Макс. значение", expect_value="")
            base.input(label="МТКП", value="1")

        with allure.step("5 - 1 dona bonusni belgilash"):
            base.ui_select(label="Тип бонуса", value="Кол-во")
            select_action_product(page, product_name=product_name, index=1)
            base.input(label="Значение", value="1")
            base.ui_select(label="Тип условия", expect_value="Обычный")
            base.input(label="Мин. значение", expect_value="100000")

        with allure.step("6 - Aksiyani saqlash va ro'yxatga qaytish"):
            base.click(name="Завершить", exact=True)
            base.confirm_biruni("Сохранить?")
            base.expect_page(heading="Акции", url="anor/mcg/action_list")
    else:
        start_date, end_date = existing["start_date"], existing["end_date"]

    with allure.step("7 - ID ustuni va saqlangan aksiya qiymatlarini tekshirish"):
        action_id_index = base.grid_setting(menu_name="Настройка таблицы", field_name="ИД", search_name="Название")
        base.grid_controller(search=action_name)
        action_row = base.grid(action_name, "Сумма", start_date, end_date, "Активный")
        action_id = int(base.grid_cell(action_row, action_id_index, return_value=True).strip())
        if action_id <= 0:
            raise AssertionError("Saqlangan aksiya IDsi musbat integer bo'lishi kerak")

    with allure.step("8 - Aksiya ma’lumotlarini saqlash"):
        action_data = {
            "action_id": action_id,
            "name": action_name,
            "code": action_code,
            "calc_kind": "Сумма",
            "rule_kind": "Обычный",
            "threshold": "100000",
            "bonus_kind": "Кол-во",
            "bonus_value": "1",
            "product_name": product_name,
            "room_name": room_name,
            "price_type_name": price_type_name,
            "start_date": start_date,
            "end_date": end_date,
        }
        save_data("action_amount_bonus", action_data, path=ACTION_DATA_PATH)

# ----------------------------------------------------------------------------------------------------------------------


@allure.title("04 - 100 000 summaga 1 dona bonus aksiyasi")
def test_amount_bonus(page, code):
    with allure.step("User profil bilan setup filialiga kirish"):
        authorization(page, who="user", code=code)
        AutoBasePage(page).switch_filial(name=f"filial-pw{code}")
    run_amount_bonus(page, code)
