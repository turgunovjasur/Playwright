"""Shared navigation from Smartup lists to create and view forms."""
import re

import allure

from utils.base_pages import UI_TIMEOUT_MS
from utils.base_pages.auto_base_page import AutoBasePage
from utils.report_safety import safe_text
from utils.base_pages.page_errors import is_module_load_error

ORDER_VIEW_BUTTON_NAME = re.compile(r"^Просмотр(?:еть)?$")


def open_form_from_list(page, *, heading, url, button="Создать", timeout=UI_TIMEOUT_MS):
    """Click a navigation button, verify the destination, recover one failed JS import."""
    base = AutoBasePage(page)
    source = page.url
    for attempt in range(2):
        base.click(name=button, exact=True, timeout=timeout)
        state = page.wait_for_function("""source => {
            if (location.href !== source) return {navigated: true};
            const dialog = document.querySelector('[role="dialog"] smt-alert-dialog');
            if (dialog?.getClientRects().length) return {error: dialog.innerText};
        }""", arg=source, timeout=timeout).json_value()
        if state.get("navigated"):
            base.expect_page(heading=heading, url=url, timeout=timeout)
            return
        message = state["error"]
        if attempt or page.url != source or not is_module_load_error(message, source):
            raise AssertionError(f"{heading}: {safe_text(message)}")
        with allure.step("Forma moduli yuklanmadi — ro‘yxatni bir marta qayta ochish"):
            page.reload(wait_until="domcontentloaded", timeout=timeout)
            base.expect_page(url=re.compile("^" + re.escape(source) + "$"), timeout=timeout)


def open_users(base):
    base.navigate_to(tab="Главное", name="Пользователи")
    base.expect_page(heading="Пользователи", url="anor/mr/user_list")


def open_suppliers(base):
    base.navigate_to(tab="Склад", name="Поставщики")
    base.expect_page(heading="Поставщики", url="supplier_list")


def open_rooms(base):
    base.navigate_to(tab="Справочники", name="Рабочие зоны")
    base.expect_page(heading="Рабочие зоны", url="trade/trf/room_list")


def open_warehouses(base):
    base.navigate_to(tab="Склад", name="Склады")
    base.expect_page(heading="Склады", url="warehouse_list")


def open_price_types(base):
    base.navigate_to(tab="Справочники", name="Цены")
    base.expect_page(heading="Цены", url="anor/mkr/price_type_list")


def open_legal_persons(base):
    base.navigate_to(tab="Справочники", name="Юридические лица")
    base.expect_page(heading="Юридические лица", url="legal_person_list")


def expect_room_attachment(base, room_name):
    base.expect_page(heading=f"Рабочая зона (прикрепление): {room_name}", url="room_attachment")


def open_room_attachment(base, room_name):
    base.grid(room_name, click=True)
    base.click(name="Прикрепление", exact=True)
    expect_room_attachment(base, room_name)
