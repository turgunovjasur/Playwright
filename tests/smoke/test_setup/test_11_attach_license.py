import os
import re
from contextlib import closing
from urllib.parse import urlsplit

import allure

from tests.api.core.client import SmartupAPI, positive_id, require_fields
from tests.smoke.flows.flow_authorization import authorization, current_company_code
from tests.smoke.test_setup.flow_setup.flow_license import (
    license_purchase_server_unsupported,
    open_admin_licenses,
    skip_license_flow_if_needed,
    switch_to_license_admin,
    xtrade_license_rows,
)
from utils.base_pages.auto_base_page import AutoBasePage
from utils.data_store import load_data

pytestmark = [allure.epic("Smoke"), allure.feature("Setup"), allure.story("License")]

ATTACHED_USERS = re.compile(r"^\s*(?:Прикрепленные пользователи|Пользователи прикрепленные к лицензии)\s*$")


def _online_license(code):
    """Yangi kabinetda ko‘rinmaydigan ERP hujjati va avvalgi QA loginini faqat o‘qish."""
    company = current_company_code()
    with closing(SmartupAPI(os.environ["COMPANY_URL"])) as api:
        api.login(f"admin@{company}", os.environ["COMPANY_PASSWORD"])
        api.use_filial(api.admin_filial_id)
        rows = api.table("biruni/kl/license_list:table_license", ["license_id", "license_name", "status"], filters=["status", "=", ["A"]])
        active = [row for row in rows if row["license_name"] == "ERP users" and row["status"] == "A"]
        if len(active) != 1:
            raise AssertionError(f"Smartup Online: bitta faol ERP users litsenziyasi kutilgan, topildi: {len(active)}")
        license_id = positive_id(active[0]["license_id"])
        target = api.model("anor/mr/user_view", user_id=positive_id(load_data("user_id")))
        require_fields(target, login=f"user-pw{code}", state="A")
        attached = api.table("biruni/kl/license_user_list:table", ["name", "login"], data={"license_id": license_id, "attached": "Y", "filter_license_id": None})
        if not attached:
            return license_id, None
        if len(attached) != 1:
            raise AssertionError("ERP users litsenziyasida bir nechta foydalanuvchi bor. Hech kim ajratilmadi.")
        owner = attached[0]
        match = re.fullmatch(r"natural_person-pw(\d{6})", owner["name"] or "")
        if not match or owner["login"] != f"user-pw{match[1]}@{company}":
            raise AssertionError("ERP users litsenziyasi QA foydalanuvchisiga tegishli emas. Hech kim ajratilmadi.")
        return license_id, owner["login"]


# ----------------------------------------------------------------------------------------------------------------------

def run_attach_license(page, code, logger):
    """Testcase: faol ERP users litsenziyasini natural_person-pw{code} foydalanuvchisiga ulash.

    1. Smartup Online'da mavjud faol ERP litsenziyasini aniqlash, boshqa muhitda hujjatlarni ochish.
    2. "ERP users" litsenziyasining biriktirilgan foydalanuvchilar sahifasini ochish.
    3. Online'da joriy biriktirishni tasdiqlash yoki avvalgi QA foydalanuvchisini ajratish.
       Xtrade'da yangi xaridning bo'sh ro'yxatini tekshirish.
    4. Доступные пользователи sahifasini ochish.
    5. natural_person-pw{code} foydalanuvchisini topib ulash.
    6. To'liq sahifada biriktirilgan loginni tekshirish yoki oynani yopib, litsenziyalarga qaytish.

    Online kabinetida ERP hujjati ko'rinmaydi. ID va hisoblarni API orqali
    tekshiramiz, ajratish va biriktirishni brauzerda bajaramiz. Joriy login
    allaqachon biriktirilgan bo'lsa 3-qadamda yakunlaymiz.
    DISABLE_LICENSE_POLICY yoqilgan bo'lsa flow o'tkazib yuboriladi.
    """
    if skip_license_flow_if_needed(logger, "Litsenziyani foydalanuvchiga ulash"):
        return

    base = AutoBasePage(page)

    online = license_purchase_server_unsupported()
    person = f"natural_person-pw{code}"
    login = f"user-pw{code}"
    previous_login = None
    with allure.step("1 - ERP users litsenziyasini aniqlash"):
        if online:
            login = f"{login}@{current_company_code()}"
            switch_to_license_admin(page, base)
            license_id, previous_login = _online_license(code)
        else:
            open_admin_licenses(page, base)
            base.tab(name="Лицензии и документы", section=True)
            base.text("Лицензии и документы")

    with allure.step("2 - ERP users litsenziyasining foydalanuvchilar sahifasini ochish"):
        xtrade = urlsplit(page.url).path.startswith("/xtrade/a2/")
        if online:
            base.open_route(f"biruni/kl/license_user_list?license_id={license_id}", heading=ATTACHED_USERS)
        else:
            if xtrade:
                purchase = load_data("ui_purchased_license")
                assert purchase["code"] == str(code), "Litsenziya joriy setup runiga tegishli emas"
                base.grid("ERP users")
                row = xtrade_license_rows(page).filter(has=page.get_by_text(purchase["created_on"], exact=True))
                assert row.count() == 1, "Joriy xaridning yagona qatori topilmadi"
                row.get_by_text("ERP users", exact=True).click()
            else:
                base.grid("ERP users", click=True)
            base.click(name="Прикрепить пользователей")
            base.expect_page(heading=ATTACHED_USERS, url="biruni/kl/license_user_list")
        base.wait_for_loader()

    with allure.step("3 - Litsenziya biriktirmalarini tekshirish"):
        if online and previous_login == login:
            base.grid(person, login)
            logger.info("Joriy QA foydalanuvchisiga litsenziya allaqachon biriktirilgan")
            return
        if previous_login or (not online and not xtrade and not base.grid(state="empty", return_bool=True)):
            if previous_login:
                base.grid(previous_login, checkbox="row")
                base.click(name="Открепить 1", exact=True)
            else:
                base.grid(checkbox="all")
                base.click(name="Открепить")
            base.confirm_biruni(re.compile(r"Открепить пользователей в количестве|Detach \d+ user\(s\)\?"))
            base.wait_for_loader()
        base.grid(state="empty")

    with allure.step("4 - Mavjud foydalanuvchilar sahifasini ochish"):
        base.tab(name="Доступные")
        base.expect_page(heading=re.compile(r"^\s*(?:Доступные пользователи|Пользователи прикрепленные к лицензии)\s*$"))  # navigation: same-url - Available tab updates users inside the open license-user page.
        base.wait_for_loader()

    with allure.step("5 - Foydalanuvchini litsenziyaga ulash"):
        base.grid_controller(search=person)
        if online:
            base.grid(person, login, click=True)
        else:
            base.grid(person, click=True)
        base.click(name="Прикрепить")
        base.confirm_biruni(re.compile(r"Прикрепить (?:пользователя|форму)"))
        base.wait_for_loader()
        base.grid(state="empty")
        base.expect_page(heading=re.compile(r"^\s*(?:Доступные пользователи|Пользователи прикрепленные к лицензии)\s*$"))  # navigation: same-url - Attaching a user refreshes the current available-users tab.

    with allure.step("6 - Biriktirilgan foydalanuvchini tekshirish va litsenziyalarga qaytish"):
        if not (xtrade or online):
            base.click(name="Закрыть")
        else:
            base.tab(name="Прикрепленные")
            base.grid_controller(search=person)
            base.grid(person, login)
            # This full-page A2 list has no Close button.
            base.navigate_to(tab="Главное", name="Лицензии")
        base.expect_page(heading="Лицензии", url="biruni/kl/license_list")

# ----------------------------------------------------------------------------------------------------------------------

@allure.title("Foydalanuvchiga litsenziya ulash")
def test_attach_license(page, code, logger):
    authorization(page, who="admin")
    run_attach_license(page, code, logger)
