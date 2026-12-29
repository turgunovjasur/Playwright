"""Shared ТМЦ list, card and single-product pricing actions."""

import re

INVENTORY_VIEW_HEADING = re.compile(r"^\s*ТМЦ\s+\(просмотр\)(?:\s*:\s*\S.*)?\s*$")
INVENTORY_LIST = "anor/mr/product/inventory_list"


def open_inventory_list(base):
    base.navigate_to(tab="Справочники", name="ТМЦ")
    base.expect_page(heading="ТМЦ", url=INVENTORY_LIST)


def start_inventory_product(base, *, code, name, measure, sector):
    base.click(name="Создать", exact=True)
    base.expect_page(heading="ТМЦ (создание)", url=re.compile(r"anor/mr/product/inventory(?:\+|%2[bB])add(?:[?#]|$)"))
    base.input(label="Код", value=code)
    base.input(label="Название", value=name)
    # The list opens with its first ten units only, sorted by short name, and the
    # API tests add "QAI..." units that sort before "шт". Search for the unit instead.
    base.b_input(label="Ед. изм.", value=measure)
    base.multiselect(label="Наборы ТМЦ", expect_value=sector)


def enter_inventory_view(base, action):
    base.click(name=action, exact=True)
    base.expect_page(heading=INVENTORY_VIEW_HEADING, url="inventory_view?product_id=")


def view_inventory_product(base, *, code, name):
    enter_inventory_view(base, "Просмотреть")
    base.form_view(label="Код", expect_value=code)
    base.form_view(label="Название", expect_value=name)


def open_product_prices(base, code, name):
    # A2 can keep the row expanded after closing the card.
    action = base.page.get_by_role("button", name="Установить цены", exact=True).filter(visible=True)
    base.grid(code, name, click=action.count() == 0)
    base.click(name="Установить цены", exact=True)
    base.expect_page(heading="ТМЦ (установка цен)", url="anor/mr/product/product_set_price")


def product_price(base, price_type, amount, *, verify=False):
    """Use the same row and gross price column for writes and readback."""
    options = {"expect_value": amount} if verify else {"value": amount, "press_tab": True}
    base.input(label="Цена с НДС и акцизом", row_text=price_type, **options)


def save_product_prices(base):
    base.click(name="Сохранить", exact=True)
    base.confirm_biruni(expected_text="Сохранить?")
    base.expect_page(heading="ТМЦ", url=INVENTORY_LIST)


def close_inventory_form(base):
    base.click(name="Закрыть", exact=True)
    base.expect_page(heading="ТМЦ", url="inventory_list")
