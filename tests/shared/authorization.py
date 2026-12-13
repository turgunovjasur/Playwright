import os
import re

import allure
from playwright.sync_api import expect

from scripts.meros_profile import is_meros
from utils.base_pages import UI_TIMEOUT_MS
from utils.base_pages.base_page import BasePage
from utils.base_pages.page_reporting import capture_filial
from utils.data_store import load_data
from utils.report_context import confirm_login, start_login

# ----------------------------------------------------------------------------------------------------------------------

def current_company_code():
    value = os.environ["COMPANY_CODE"]
    if value == "1":
        return load_data("company_code")
    return value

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
    if (is_meros(company_url) and profile == "admin" and email == f"admin@{current_company_code()}"
            and os.environ.get("MEROS_CLOSE_ADMIN_SESSIONS") == "1"):
        # The dashboard URL appears before the shell receives a session-limit response.
        with page.expect_response(
            lambda response: response.url.split("?", 1)[0].endswith("/trade/tcc/app$widget_session"),
            timeout=UI_TIMEOUT_MS,
        ) as access:
            base.click(name="Войти")
        if access.value.status == 409:
            page.wait_for_url(re.compile(r"/concurrent_session_list(?:[/?#]|$)"), timeout=UI_TIMEOUT_MS)
            sessions = page.get_by_role("button", name=re.compile(r"^Close session "))
            sessions.last.click(timeout=UI_TIMEOUT_MS)
    else:
        base.click(name="Войти")
    if is_meros(company_url) and profile == "user" and match:
        # This is the setup-created operator. The UI lists its other sessions.
        close_session = page.get_by_role("button", name=re.compile(r"^Close session "))
        page.add_locator_handler(close_session.first, lambda: close_session.last.click(), times=1)

# ----------------------------------------------------------------------------------------------------------------------

def dashboard(page):
    # BasePage(page).expect_page(heading="Trade", url="dashboard", timeout=UI_TIMEOUT_MS)
    BasePage(page).expect_page(url="dashboard", timeout=UI_TIMEOUT_MS)
    confirm_login(page)
    capture_filial(page)

# ----------------------------------------------------------------------------------------------------------------------

def authorization(page, *, who, code=None):
    """Rolga qarab tizimga kiradi.

    who:
        "admin" → admin@{current_company_code} + COMPANY_PASSWORD
        "head"  → HEAD_ADMIN_EMAIL + HEAD_ADMIN_PASSWORD (company yaratish uchun)
        "user"  → user-pw{code}@{company} + USER_PASSWORD

    Credentiallar faqat who qiymatiga qarab tanlanadi.
    who="user" uchun code fixture qiymati majburiy; setup NEW_CODE'ni qo'llaydi,
    setupsiz run esa saqlangan baseline code'ni ishlatadi.
    """
    if who == "admin":
        email = f"admin@{current_company_code()}"
        password = os.environ["COMPANY_PASSWORD"]
    elif who == "head":
        email = os.environ["HEAD_ADMIN_EMAIL"]
        password = os.environ["HEAD_ADMIN_PASSWORD"]
    elif who == "user":
        email = f"user-pw{code}@{current_company_code()}"
        password = os.environ["USER_PASSWORD"]
    else:
        raise ValueError(f"authorization: noma'lum who={who!r}. 'admin', 'user' yoki 'head' bo'lishi kerak.")

    login(page, email=email, password=password, profile=who)
    dashboard(page)

# ----------------------------------------------------------------------------------------------------------------------
