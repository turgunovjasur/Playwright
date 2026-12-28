"""Guruhning o‘z yetkazib beruvchisi va xarid qilinadigan yagona mahsuloti."""
import allure
from playwright.sync_api import expect

from tests.shared.navigation import open_suppliers
from tests.test_orders.helpers.navigation import OrderPage
from tests.shared.list_search import find_list_record
from tests.test_suppliers.flow_supplier.creation import fill_new_supplier


def run_prepare_supplier(case, *, additional_products=()):
    base = OrderPage(case.page)
    supplier = "QA-Supplier-" + case.reference
    with allure.step("Yetkazib beruvchini o‘z kodi bilan topish"):
        open_suppliers(base)
        saved = find_list_record(base, "supplier_list", "code", supplier)
    if saved is None:
        fill_new_supplier(case.page, supplier_name=supplier, supplier_code=supplier)
        with allure.step("Yetkazib beruvchini saqlash"):
            base.click(name="Сохранить", exact=True)
            base.confirm_biruni("Сохранить")
            base.expect_page(heading="Поставщики", url="supplier_list")
    with allure.step("Shu yetkazib beruvchining ТМЦ ro‘yxatini ochish"):
        base.grid_controller(search=supplier)
        base.grid(supplier, "Активный", click=True)
        base.click(name="Прикрепить ТМЦ", exact=True)
        base.expect_page(heading="Поставщики (прикрепление ТМЦ)", url="supplier_product_list")
    with allure.step("Guruh mahsulotini biriktirish va biriktirilgan ro‘yxatdan o‘qish"):
        for product in (case.product, *additional_products):
            base.tab(name="Прикрепленные")
            if additional_products:
                base.grid_controller(search=product)
            attached = case.page.get_by_text(product, exact=True)
            empty = case.page.get_by_text("Нет результатов", exact=True)
            expect(attached.or_(empty)).to_be_visible()
            if empty.is_visible():
                base.tab(name="Доступные")
                base.grid_controller(search=product)
                base.grid(product, click=True)
                _attach_selected(base)
                base.grid_controller(search=product)
            base.grid(product)
        case.workflow["purchase_supplier"] = supplier
        case.checkpoint()


def attach_supplier_to_room(case):
    """The cashout form lists only legal persons attached to the user's room."""
    base = OrderPage(case.page)
    supplier = case.workflow["purchase_supplier"]
    base.navigate_to(tab="Справочники", name="Рабочие зоны")
    base.expect_page(heading="Рабочие зоны", url="room_list")
    base.grid(case.room, click=True)
    base.click(name="Прикрепление", exact=True)
    base.expect_page(heading=f"Рабочая зона (прикрепление): {case.room}", url="room_attachment")
    base.tab(name="Юридические лица", section=True)
    base.tab(name="Прикрепленные")
    base.grid_controller(search=supplier)
    base.wait_for_loader()
    if not base.grid(supplier, return_bool=True):
        base.tab(name="Доступные")
        base.grid_controller(search=supplier)
        base.grid(supplier, click=True)
        _attach_selected(base)
        base.grid_controller(search=supplier)
    base.grid(supplier, "Активный")


def _attach_selected(base):
    base.click(name="Прикрепить", exact=True)
    base.confirm_biruni("Прикрепить")
    base.tab(name="Прикрепленные")


def prepare_group_supplier(purchase_case, group, *, attach_room=False, additional_products=()):
    with purchase_case(group) as case:
        run_prepare_supplier(case, additional_products=additional_products)
        if attach_room:
            attach_supplier_to_room(case)
