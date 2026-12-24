"""Har 10 dona mahsulot uchun 1 dona bonus beruvchi siklik aksiya yaratish."""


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
    allure.story("05 - Har 10 dona mahsulotga 1 dona siklik bonus aksiyasi"),
]

# ----------------------------------------------------------------------------------------------------------------------


def run_cyclic_bonus(page, code):
    """Har 10 dona mahsulot uchun 1 dona bonus beruvchi siklik aksiya yaratish.

    1. Aksiyalar ro'yxatidan yaratish formasini ochish.
    2. Nom, kod, sanalar, ish zonasi, ombor va narx turini belgilash.
    3. Shartlar bosqichiga o'tish.
    4. Циклично shart: setup mahsuloti uchun 10 chegarasini belgilash.
    5. Кол-во bonusi: setup mahsulotiga 1 dona berish.
    6. Saqlash va ro'yxatga qaytish.
    7. ID ustunini yoqish va saqlangan aksiyani ro'yxatda tekshirish.
    8. Tekshirilgan aksiya ma’lumotlarini saqlash.
    """
    action_name = f"action-cyclic-bonus-pw{code}"
    action_code = f"c_acb_pw{code}"
    action_data = ensure_action(
        page, code=code, action_name=action_name, action_code=action_code,
        calc_kind="Кол-во", rule_kind="Циклично", threshold="10",
        bonus_kind="Кол-во", bonus_value="1",
    )
    with allure.step("8 - Aksiya ma’lumotlarini saqlash"):
        save_data("action_cyclic_bonus", action_data)

# ----------------------------------------------------------------------------------------------------------------------


@allure.title("05 - Har 10 dona mahsulotga 1 dona siklik bonus aksiyasi")
def test_cyclic_bonus(page, code):
    with allure.step("User profil bilan setup filialiga kirish"):
        authorization(page, who="user", code=code)
        AutoBasePage(page).switch_filial(name=f"filial-pw{code}")
    run_cyclic_bonus(page, code)
