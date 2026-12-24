import allure

from tests.shared.inventory import (
    INVENTORY_LIST,
    open_inventory_list,
    open_product_prices,
    product_price_input,
    save_product_prices,
    start_inventory_product,
    view_inventory_product,
)
from tests.shared.list_search import find_list_record
from utils.base_pages.auto_base_page import AutoBasePage


def create_product_with_price(
    page,
    *,
    product_name,
    product_code,
    sector_name,
    price_type_name,
    price,
    price_label,
):
    """Bitta TMC yaratadi, view URLni qaytaradi va tegishli narxni belgilaydi."""
    base = AutoBasePage(page)

    with allure.step(f"1 - {price_label} TMC ro'yxatini ochish"):
        open_inventory_list(base)

    with allure.step(f"2 - {price_label} TMC yaratish formasini ochish va to'ldirish"):
        product_exists = find_list_record(base, "inventory_list", "code", product_code) is not None
        if not product_exists:
            start_inventory_product(base, code=product_code, name=product_name, measure="шт", sector=sector_name)
            base.checkbox(label="Активный", expect_checked=True)
            base.checkbox(label="Товар", checked=True)
        else:
            with allure.step("Oldingi urinishda saqlangan TMC kodi va nomini tekshirish"):
                base.grid(product_code, product_name)

    with allure.step(f"3 - {price_label} TMCni saqlash va ro'yxatda tekshirish"):
        if not product_exists:
            base.click(name="Сохранить", exact=True)
        base.expect_page(heading="ТМЦ", url=INVENTORY_LIST)
        base.grid_controller(search=product_code)
        base.grid(product_code, product_name, click=True)

    with allure.step(f"4 - {price_label} TMC view formasini ochish va ID olish"):
        view_inventory_product(base, code=product_code, name=product_name)
        product_view_url = page.url

    with allure.step(f"5 - {price_label} TMC view formasini yopish"):
        base.click(name="Закрыть", exact=True)
        base.expect_page(heading="ТМЦ", url=INVENTORY_LIST)

    with allure.step(f"6 - {price_label} TMC narx formasini ochish"):
        open_product_prices(base, product_code, product_name)

    with allure.step(f"7 - {price_label} narxni saqlash va TMCni ro'yxatda tekshirish"):
        base.input(locator=product_price_input(base, price_type_name), value=price, press_tab=True)
        save_product_prices(base)
        base.grid_controller(search=product_code)
        base.grid(product_code, product_name)

    return product_view_url
