import os
import re
from urllib.parse import urlsplit

import allure
from playwright.sync_api import expect

from tests.shared.company_admin import new_admin_password, prepare_admin_login
from utils.base_pages.auto_base_page import AutoBasePage
from utils.base_pages import UI_TIMEOUT_MS
from utils.base_pages.base_page import BasePage
from utils.base_pages.page_reporting import capture_filial
from utils.data_store import load_data
from utils.report_context import confirm_login, start_login

PASSWORD_ROUTE = "biruni/md/change_password"

# ----------------------------------------------------------------------------------------------------------------------

def current_company_code():
    value = os.environ["COMPANY_CODE"]
    if value == "1":
        return load_data("company_code")
    return value


def user_credentials(code):
    return f"user-pw{code}@{current_company_code()}", os.environ["USER_PASSWORD"]

# ----------------------------------------------------------------------------------------------------------------------

def _dismiss_announcement(announcement):
    """Login ortidan ko'ringan e'lonni yopib, navigatsiyani ochadi."""
    with allure.step("Login ortidan ochilgan e'lon oynasini yopish"):
        announcement.locator(".announcement_dismiss").click(timeout=UI_TIMEOUT_MS)
        expect(announcement).to_be_hidden(timeout=UI_TIMEOUT_MS)


def install_announcement_handler(page):
    announcement = page.locator(".announcement_widget")
    page.remove_locator_handler(announcement)
    page.add_locator_handler(announcement, _dismiss_announcement)


def login(page, email=None, password=None, *, profile=None):
    email = email or f"admin@{current_company_code()}"
    password = password or os.environ["COMPANY_PASSWORD"]
    company_url = os.environ["COMPANY_URL"]
    account, _, company = email.rpartition("@")
    profile = profile or ("admin" if account == "admin" else "user" if account.startswith("user-pw") else "custom")
    match = re.fullmatch(r"user-pw(\d+)", account)
    start_login(page, server=company_url, company=company if profile != "head" else "", profile=profile, login=email, password=password, code=match.group(1) if match else None)

    # E'lon login javobidan keyin kechroq ochilishi ham mumkin.
    install_announcement_handler(page)

    page.goto(f"{company_url}/a2/auth/login")

    base = BasePage(page)
    # Current login uses accessible labels; older deployments use placeholders.
    base.input(locator=page.get_by_label("Логин", exact=True).or_(
        page.get_by_placeholder("Логин@компания", exact=True)), value=email)
    base.input(locator=page.get_by_label("Пароль", exact=True).or_(
        page.get_by_placeholder("Пароль", exact=True)), value=password)
    base.click(name="Войти")

# ----------------------------------------------------------------------------------------------------------------------

def dashboard(page):
    BasePage(page).expect_page(url="dashboard", timeout=UI_TIMEOUT_MS)
    confirm_login(page)
    capture_filial(page)

# ----------------------------------------------------------------------------------------------------------------------

def change_password_and_relogin(page, *, email, current_password, new_password):
    """Admin va user uchun majburiy parol formasini tasdiqlab, yangi sessiya ochadi."""
    base = AutoBasePage(page)
    with allure.step("2 - Parol formasi ochilganini va e'lon bilan to'silmaganini tekshirish"):
        base.expect_page(url=PASSWORD_ROUTE)
        base.text(root=".alert-icon")
        expect(page.locator(".announcement_widget")).to_be_hidden()

    with allure.step("3 - Yangi parol kiritish va tasdiqlash"):
        base.input(label="Текущий пароль", value=current_password)
        base.input(label="Новый пароль", value=new_password, press_tab=True)
        base.input(label="Подтверждение пароля", value=new_password)
        base.click(name="Подтвердить")
        base.confirm_biruni()
        # Confirm oynasi save so'rovidan oldin yopilishi mumkin.
        expect(page).not_to_have_url(re.compile(re.escape(PASSWORD_ROUTE)), timeout=UI_TIMEOUT_MS)

    with allure.step("4 - Parol tasdiqlangandan keyin majburiy qayta login"):
        login(page, email=email, password=new_password)
        dashboard(page)


def authorization(page, *, who, code=None):
    """Rolga qarab tizimga kiradi.

    who:
        "admin" → admin@{current_company_code} + COMPANY_PASSWORD
        "head"  → HEAD_ADMIN_EMAIL + HEAD_ADMIN_PASSWORD (company yaratish uchun)
        "user"  → user-pw{code}@{company} + USER_PASSWORD

    Faqat Setup yaratgan company adminining birinchi loginida parol almashtirilishi mumkin.
    who="user" uchun code fixture qiymati majburiy; setup NEW_CODE'ni qo'llaydi,
    setupsiz run esa saqlangan baseline code'ni ishlatadi.
    """
    first_login_file = None
    if who == "admin":
        company = current_company_code()
        email = f"admin@{company}"
        first_login_file = prepare_admin_login(company)
        password = os.environ["COMPANY_PASSWORD"]
    elif who == "head":
        email = os.environ["HEAD_ADMIN_EMAIL"]
        password = os.environ["HEAD_ADMIN_PASSWORD"]
    elif who == "user":
        email, password = user_credentials(code)
    else:
        raise ValueError(f"authorization: noma'lum who={who!r}. 'admin', 'user' yoki 'head' bo'lishi kerak.")

    login(page, email=email, password=password, profile=who)
    if first_login_file:
        with allure.step("1 - Yangi admin uchun dashboard yoki parol formasini kutish"):
            server = re.escape(os.environ["COMPANY_URL"])
            AutoBasePage(page).expect_page(
                url=re.compile(rf"^{server}/(?:[^?#]*/)?(?:dashboard|{PASSWORD_ROUTE})/?(?:[?#]|$)")
            )
        if urlsplit(page.url).path.rstrip("/").endswith(f"/{PASSWORD_ROUTE}"):
            with new_admin_password(first_login_file, company) as new_password:
                change_password_and_relogin(
                    page, email=email, current_password=password, new_password=new_password,
                )
            return
    dashboard(page)

# ----------------------------------------------------------------------------------------------------------------------


def login_filial_admin(page, code):
    base = AutoBasePage(page)
    authorization(page, who="admin")
    base.switch_filial(name=f"filial-pw{code}")
