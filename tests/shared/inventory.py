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
    base.b_input(label="Ед. изм.", value=measure, search_text="")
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


def product_price_input(base, price_type):
    table = base.page.get_by_text("Цена с НДС и акцизом", exact=True).filter(visible=True).locator(
        "xpath=ancestor::*[self::b-grid or self::b-pg-grid or self::table or self::smt-data-table or self::smt-table][1]"
    )
    row = base.grid(price_type, root=table)
    # This editor's gross-price column follows the purchase cost.
    return base.grid_cell(row, 4).locator("input:visible")


def save_product_prices(base):
    base.click(name="Сохранить", exact=True)
    base.confirm_biruni(expected_text="Сохранить?")
    base.expect_page(heading="ТМЦ", url=INVENTORY_LIST)


def close_inventory_form(base):
    base.click(name="Закрыть", exact=True)
    base.expect_page(heading="ТМЦ", url="inventory_list")
