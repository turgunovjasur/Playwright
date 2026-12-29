import re

import allure
from playwright.sync_api import Page

from utils.helper_utils import query_int_from_url
from utils.base_pages.auto_base_page import AutoBasePage


def open_natural_person_list(page: Page, *, step_name: str) -> None:
    """Jismoniy shaxslar ro'yxatini ochadi va sahifa holatini tekshiradi."""
    base = AutoBasePage(page)
    with allure.step(step_name):
        if not page.url.split("?", 1)[0].endswith("/anor/mr/person/natural_person_list"):
            base.navigate_to(tab="Справочники", name="Физические лица")
        base.expect_page(heading="Физические лица", url="anor/mr/person/natural_person_list")


# ----------------------------------------------------------------------------------------------------------------------

def open_natural_person_create(page: Page, *, step_name: str) -> None:
    """Jismoniy shaxs yaratish formasini ochadi."""
    base = AutoBasePage(page)
    with allure.step(step_name):
        base.click(name="Создать")
        base.expect_page(heading="Физическое лицо (создание)", url=re.compile(r"anor/mr/person/natural_person(?:\+|%2[bB])add(?:[?#]|$)"))


# ----------------------------------------------------------------------------------------------------------------------

def create_natural_person(page: Page, name: str, person_code: str, *, step_name: str, client: bool = False) -> None:
    """Ochiq create formani to'ldirib, jismoniy shaxsni saqlaydi."""
    base = AutoBasePage(page)
    with allure.step(step_name):
        base.b_input(
            label="Имя", ng_model="d.first_name", action="enter_new",
            search_text=name, lookup_route=":table_persons",
        )
        base.input(label="Код", value=person_code)
        if client:
            base.checkbox(label="Клиент", checked=True)
        base.checkbox(label="Статус", expect_checked=True)
        base.click(name="Сохранить", exact=True)
        base.confirm_biruni()
        base.expect_page(heading="Физические лица", url="anor/mr/person/natural_person_list")


# ----------------------------------------------------------------------------------------------------------------------

def open_natural_person_view(page: Page, name: str, *, step_name: str) -> None:
    """Tanlangan jismoniy shaxs view formasini ochadi."""
    base = AutoBasePage(page)
    with allure.step(step_name):
        base.grid(name, click=True)
        base.click(name="Просмотр", exact=True)
        base.expect_page(heading="Физическое лицо (просмотр)", url="anor/mr/person/natural_person_view")


# ----------------------------------------------------------------------------------------------------------------------

def close_natural_person_view(page: Page, *, step_name: str) -> None:
    """Jismoniy shaxs view formasini yopib, ro'yxatga qaytadi."""
    base = AutoBasePage(page)
    with allure.step(step_name):
        base.click(name="Закрыть")
        base.expect_page(heading="Физические лица", url="anor/mr/person/natural_person_list")


def verify_person_and_read_id(page, *, person_code, person_name):
    base = AutoBasePage(page)
    with allure.step("4 - Ro'yxatda yaratilgan shaxsni tekshirish"):
        base.grid_controller(search=person_code)
        base.grid(person_name, "Активный")

    open_natural_person_view(page, person_name, step_name="5 - Jismoniy shaxs view formasini ochish")

    with allure.step("6 - View formasida nom va statusni tekshirish"):
        base.text(person_name, "Активный", include_input_values=True)
    return query_int_from_url(page.url, "person_id")
