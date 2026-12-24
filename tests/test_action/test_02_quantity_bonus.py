"""10 dona mahsulot xaridiga shu mahsulotdan 1 dona bonus beruvchi aksiya yaratish."""


import allure
import pytest

from tests.test_action.flow_action.flow_action import ensure_action
from tests.shared.authorization import authorization
from utils.base_pages.auto_base_page import AutoBasePage
from utils.data_store import save_data


pytestmark = [
    pytest.mark.ui_group("Action", independent=True),
    allure.epic("Action"),
    allure.feature("Aksiyalar"),
    allure.story("02 - 10 dona mahsulotga 1 dona bonus aksiyasi"),
]

# ----------------------------------------------------------------------------------------------------------------------


def run_quantity_bonus(page, code):
    """10 dona mahsulot xaridiga shu mahsulotdan 1 dona bonus beruvchi aksiya yaratish.

    1. Aksiyalar ro'yxatidan yaratish formasini ochish.
    2. Nom, kod, sanalar, ish zonasi, ombor va narx turini belgilash.
    3. Shartlar bosqichiga o'tish.
    4. Обычный shart: setup mahsuloti uchun 10 chegarasini belgilash.
    5. Кол-во bonusi: setup mahsulotiga 1 dona berish.
    6. Saqlash va ro'yxatga qaytish.
    7. ID ustunini yoqish va saqlangan aksiyani ro'yxatda tekshirish.
    8. Tekshirilgan aksiya ma’lumotlarini saqlash.
    """
    action_name = f"action-quantity-bonus-pw{code}"
    action_code = f"c_aqb_pw{code}"
    action_data = ensure_action(
        page, code=code, action_name=action_name, action_code=action_code,
        calc_kind="Кол-во", rule_kind="Обычный", threshold="10",
        bonus_kind="Кол-во", bonus_value="1",
    )
    with allure.step("8 - Aksiya ma’lumotlarini saqlash"):
        save_data("action_quantity_bonus", action_data)

# ----------------------------------------------------------------------------------------------------------------------


@allure.title("02 - 10 dona mahsulotga 1 dona bonus aksiyasi")
def test_quantity_bonus(page, code):
    with allure.step("User profil bilan setup filialiga kirish"):
        authorization(page, who="user", code=code)
        AutoBasePage(page).switch_filial(name=f"filial-pw{code}")
    run_quantity_bonus(page, code)
