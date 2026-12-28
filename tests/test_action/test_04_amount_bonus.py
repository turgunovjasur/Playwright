"""100 000 xarid summasiga shu mahsulotdan 1 dona bonus beruvchi aksiya yaratish."""

from pathlib import Path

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
    action_name = f"action-amount-bonus-pw{code}"
    action_code = f"c_aab_pw{code}"
    action_data = ensure_action(
        page, code=code, action_name=action_name, action_code=action_code,
        calc_kind="Сумма", rule_kind="Обычный", threshold="100000",
        bonus_kind="Кол-во", bonus_value="1",
    )
    with allure.step("8 - Aksiya ma’lumotlarini saqlash"):
        save_data("action_amount_bonus", action_data, path=ACTION_DATA_PATH)

# ----------------------------------------------------------------------------------------------------------------------


@allure.title("04 - 100 000 summaga 1 dona bonus aksiyasi")
def test_amount_bonus(page, code):
    with allure.step("User profil bilan setup filialiga kirish"):
        authorization(page, who="user", code=code)
        AutoBasePage(page).switch_filial(name=f"filial-pw{code}")
    run_amount_bonus(page, code)
