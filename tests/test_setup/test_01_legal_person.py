import os
import re

import allure
from faker import Faker

from tests.shared.navigation import open_legal_persons
from tests.api.helpers.bank_account import qa_account_details
from tests.shared.authorization import authorization
from tests.test_setup.flow_setup.flow_bank_account import add_settlement_account
from utils.data_store import save_data
from tests.shared.list_search import find_list_record
from utils.base_pages.auto_base_page import AutoBasePage

pytestmark = [allure.epic("UI setup"), allure.feature("Setup"), allure.story("Legal Person")]

# ----------------------------------------------------------------------------------------------------------------------

fake_ru = Faker("ru_RU")


def run_legal_person(page, code, *, include_bank=False):
    """Testcase: yangi yuridik shaxs (legal person) yaratish.

    1. Company admini bilan kirish, talab qilinsa birinchi parolni almashtirish va session code ni saqlash.
    2. Юридические лица ro‘yxatida kodni qidirish. Topilsa, saqlangan nom bilan davom etish.
    3. "Создать" -> Код (c_l_p_pw{code}) va Полное название (faker nomi) ni kiritish,
       Статус = Активный bo'lishini tekshirish.
    4. Saqlab, Юридические лица ro'yxatiga qaytishni tasdiqlash.
    5. Ro'yxatda yaratilgan yuridik shaxs kodi, nomi va "Активный" statusini tekshirish.
    6. View formasini ochib, yaratilgan qiymatlarni tekshirish.
    7. View formasini yopib, ro'yxatga qaytish.
    8. legal_person_code va legal_person_name ni data_store ga saqlash.
    """
    base = AutoBasePage(page)
    legal_code = f"c_l_p_pw{code}"

    with allure.step("1 - Company admini bilan authorization"):
        authorization(page, who="admin")
        if os.environ["COMPANY_CODE"] == "1":
            save_data("admin_login_completed", True)
        save_data("code", code)

    with allure.step("2 - Yuridik shaxslar ro'yxatiga o'tish"):
        open_legal_persons(base)

    existing = find_list_record(base, "legal_person_list", "code", legal_code)
    if existing is None:
        legal_name = f"{fake_ru.company()} legal_person-pw{code}"
        with allure.step("3 - Yangi yuridik shaxs formasini to'ldirish"):
            base.click(name="Создать")
            base.expect_page(heading="Юридическое лицо (создание)", url=re.compile(r"anor/mr/person/legal_person(?:\+|%2[bB])add(?:[?#]|$)"))
            base.input(label="Код", value=legal_code)
            base.input(label="Полное название", value=legal_name)
            base.checkbox(label="Статус", expect_checked=True)
            if include_bank:
                name, number = qa_account_details(code)
                base.tab(name="Расчетный счет")
                bank = add_settlement_account(page, base, name=name, number=number)
                base.grid(name, number, bank)

        with allure.step("4 - Saqlash va ro'yxatga qaytishni tasdiqlash"):
            base.click(name="Сохранить", exact=True)
            base.confirm_biruni("Сохранить")
            base.expect_page(heading="Юридические лица", url="anor/mr/person/legal_person_list")
    else:
        legal_name = existing["name"]

    with allure.step("5 - Ro'yxatda yaratilgan yuridik shaxsni tekshirish"):
        base.grid_controller(search=legal_code)
        base.grid(legal_code, legal_name, "Активный", click=True)

    with allure.step("6 - Yuridik shaxs view formasini ochish va tekshirish"):
        base.click(name="Просмотреть")
        base.expect_page(heading="Юридическое лицо (просмотр)", url="legal_person_view")
        base.text(legal_code, legal_name, "Активный", include_input_values=True)

    with allure.step("7 - View formasini yopib, ro'yxatga qaytish"):
        base.click(name="Закрыть", exact=True)
        base.expect_page(heading="Юридические лица", url="legal_person_list")

    with allure.step("8 - Muhim ma'lumotlarni data storega saqlash"):
        save_data("legal_person_code", legal_code)
        save_data("legal_person_name", legal_name)


@allure.title("Yuridik shaxs yaratish")
def test_legal_person(page, code):
    run_legal_person(page, code)
