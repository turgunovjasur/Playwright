from dataclasses import dataclass

import allure
from playwright.sync_api import expect

from utils.data_store import load_data
from tests.shared.authorization import authorization
from tests.shared.nps_survey import handle_nps_survey
from utils.helper_utils import query_int_from_url
from utils.base_pages import UI_TIMEOUT_MS
from utils.base_pages.auto_base_page import AutoBasePage

A2_NAVIGATION_TIMEOUT = UI_TIMEOUT_MS

# ----------------------------------------------------------------------------------------------------------------------

def navigate_to_a2(page, tab, path, timeout=A2_NAVIGATION_TIMEOUT, *, name):
    """Visit flowlarining menyu navigatsiyasini AutoBasePage orqali bajaradi.

    tab  — yuqori menyu bo'limi matni ("Продажа", "Склад", "Плагин", ...).
    name — menyudagi forma nomi ("Визиты").
    path — legacy/A2 prefiksisiz forma yo'li ("trade/tvt/visit_list").

    Mavjud consumerlar uchun tarixiy funksiya nomi saqlangan. Boshlang'ich va
    ochilgan sahifa helperlari joriy URL orqali alohida tanlanadi.
    """
    base = AutoBasePage(page)
    base.navigate_to(tab=tab, name=name, timeout=timeout)
    base.expect_page(url=path, timeout=timeout)
    expect(page).not_to_have_title("Smartup Online", timeout=timeout)

# ----------------------------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class VisitUser:
    code: str
    client_name: str
    user_person_name: str
    room_name: str


def login_visit_user(page):
    with allure.step("3 - Web user sifatida login qilish"):
        code = load_data("code")
        handle_nps_survey(page, action="close")
        authorization(page, who="user", code=code)
    return VisitUser(code, f"natural_client-pw{code}", f"natural_person-pw{code}", f"room-pw{code}")


def check_visit_user(base, user):
    base.input(label="Рабочая зона", expect_value=user.room_name)
    base.input(label="Пользователь", expect_value=user.user_person_name)
    base.input(label="Клиент", expect_value=user.client_name)


def find_visit(page, *, note, user):
    base = AutoBasePage(page)
    navigate_to_a2(page, tab="Продажа", name="Визиты", path="trade/tvt/visit_list")
    base.expect_page(heading="Визиты", url="trade/tvt/visit_list")
    base.grid_setting(menu_name="Настройка таблицы", field_name="Примечание к визиту")
    visit_id_index = base.grid_setting(menu_name="Настройка таблицы", field_name="ИД")
    base.grid_controller(search=user.client_name)
    visit_row = base.grid(note, user.client_name, user.room_name, user.user_person_name, "Новый")
    server_visit_id = int(base.grid_cell(visit_row, visit_id_index, return_value=True))
    if server_visit_id <= 0:
        raise AssertionError("Web Visit ID musbat integer emas")
    return visit_row, server_visit_id


def open_visit(page, visit_row, server_visit_id):
    base = AutoBasePage(page)
    visit_row.click()
    base.click(name="Просмотреть", exact=True)
    base.expect_page(heading="Визит (просмотр)", url="trade/tvt/visit_view")
    if query_int_from_url(page.url, "visit_id") != server_visit_id:
        raise AssertionError("Visit row ID va view URL ID bir xil emas")

    base.input(label="ID визита", expect_value=str(server_visit_id))
    base.input(label="Статус", expect_value="Новый")
