"""P01–P19. Yangi buyurtmaning «Подбор» oynasi, saqlashgacha."""
import re

import allure
from playwright.sync_api import expect

from tests.shared.amounts import parse_amount
from tests.test_orders.helpers.flows.order import open_product_picker
from tests.test_orders.helpers.flows.picker_import import OrderSelection, amount
from tests.test_orders.setup_cases.picker_import import A, B, PRICES, STOCK, USD


class Picker(OrderSelection):
    def __init__(self, case, key=A):
        super().__init__(case)
        self.open(key)

    def open(self, key):
        with allure.step("2. Подбор oynasida ombor va narx turini tanlash"):
            self.heading = open_product_picker(self.base)
            tab = self.page.get_by_role("tab", name=re.compile("^Доступные"))
            self.modal = self.page.locator("main:visible").filter(has=tab)
            expect(self.modal).to_have_count(1)
            self.base.b_input(label="Склад", value=self.warehouses[0], clear=True, root=self.modal)
            self.base.b_input(label="Тип цены", value=self.prices[key], clear=True, root=self.modal)
            self.check_product(key)

    def close(self):
        self.base.click(name="Закрыть", exact=True, root=self.modal)
        expect(self.heading).to_be_hidden()

    def change_price(self, key):
        self.clear("Тип цены")
        self.set_price(key)

    def currency(self, key):
        self.clear("Тип цены")
        expect(self.rows).to_have_count(0)
        if not self.try_currency(key):
            with allure.step("Valyuta cheklangan bo‘sh tanlovni yopish va shu buyurtmada qayta ochish"):
                self.close()
                self.open(key)
        self.check_product(key)
        self.check_product(key, sku=4 if key == USD else 3)
        expect(self.row(3 if key == USD else 4)).to_have_count(0)

    def add(self, key, sku=0, qty=1, *, selected_qty=0):
        with allure.step(f"{self.goods[sku]['code']} dan {qty} dona tanlash"):
            row = self.check_product(key, sku=sku, selected_qty=selected_qty)
            self.base.input(locator=row.locator('[data-smt-col-key="quantity"] input'), value=str(qty), press_tab=True)
            self.base.click(name="Выбранные", exact=True, root=row)
            expect(row).to_have_count(0)

    def selected(self, key=A, sku=0, qty=1):
        self.base.tab(name=re.compile("^Выбранные"), root=self.modal)
        expect(self.row(sku)).to_have_count(1)
        return self.check_selected_row(key, qty, sku)

    def check_selected_row(self, key, qty, sku=0):
        row = self.row(sku).filter(has_text=self.prices[key])
        expect(row).to_have_count(1)
        expect(row).to_contain_text(self.warehouses[0])
        self.base.input(locator=row.locator('[data-smt-col-key="quantity"] input'), expect_value=str(qty))
        expect(row.locator('[data-smt-col-key="price"]')).to_have_text(amount(PRICES[key][sku]))
        expect(row.locator('[data-smt-col-key="sold_amount"]')).to_have_text(amount(qty * PRICES[key][sku]))
        return row

    def remove(self, key, warehouse=0, *, all_rows=False):
        with allure.step("Avvalgi tanlovni qaytarish va mavjud mahsulotlarga o‘tish"):
            row = self.selected()
            if all_rows:
                expect(self.rows).to_have_count(2)
                self.check_selected_row(A, qty=1, sku=1)
                self.base.click(name="Удалить все?", exact=True, root=self.modal)
                self.base.confirm_biruni("Удалить все?")
            else:
                self.base.click(name="Доступные", exact=True, root=row)
            expect(self.rows).to_have_count(0)
            self.base.tab(name=re.compile("^Доступные"), root=self.modal)
        with allure.step("Qaytgan mahsulot faqat joriy ombor va narxda bir marta ko‘rinadi"):
            self.base.wait_for_loader()
            expected = self.row().filter(has_text=self.warehouses[warehouse]).filter(has_text=self.prices[key])
            expect(expected).to_have_count(1)
            matches = self.row()
            allure.attach("\n".join(matches.all_inner_texts()), "Bir xil kodli qatorlar", allure.attachment_type.TEXT)
            self.case.check("Filtrga mos mahsulot qatorlari soni", 1, matches.count())

    def check_second_list(self, *, first_sku_selected=0):
        expect(self.rows).to_have_count(3)
        self.check_product(B, selected_qty=first_sku_selected)
        for sku in (2, 3):
            self.check_product(B, sku=sku)

    def transfer(self, key):
        self.add(key, qty=3)
        self.selected(key, qty=3)
        self.close()
        self.check_order(key)


def run_price(case):
    picker = Picker(case)
    picker.change_price(B)
    picker.check_product(B)


def run_round_trip(case):
    picker = Picker(case)
    for key in (B, A):
        picker.change_price(key)
        picker.check_product(key)


def run_assortment(case):
    picker = Picker(case)
    picker.check_product(A, sku=1)
    expect(picker.row(2)).to_have_count(0)
    picker.change_price(B)
    picker.check_second_list()
    expect(picker.row(1)).to_have_count(0)


def run_warehouse(case):
    picker = Picker(case)
    picker.set_warehouse(1)
    picker.set_price(A)
    picker.check_product(A, 1)


def run_empty_stock(case):
    picker = Picker(case)
    picker.check_product(A, sku=3)
    picker.set_warehouse(1)
    picker.set_price(A)
    picker.check_product(A, 1)
    expect(picker.row(3)).to_have_count(0)


def run_both_filters(case):
    picker = Picker(case)
    picker.set_warehouse(1)
    picker.set_price(B)
    picker.check_product(B, 1)


def run_reset(case):
    picker = Picker(case)
    picker.clear("Тип цены")
    expect(picker.rows).to_have_count(0)
    picker.set_price(B)
    picker.check_product(B)
    picker.clear("Склад")
    expect(picker.rows).to_have_count(0)
    field = picker.base.b_input(label="Тип цены", expect_value="", root=picker.modal)
    expect(field).to_be_disabled()


def run_search(case):
    picker = Picker(case)
    code = picker.goods[0]["code"]
    picker.base.grid_controller(search=code, root=picker.modal)
    expect(picker.rows).to_have_count(1)
    picker.check_product(A)
    picker.change_price(B)
    picker.check_product(B)
    expect(picker.rows).to_have_count(1)


def run_pagination(case):
    picker = Picker(case)
    with allure.step("O‘nta qatordan keyingi ikkinchi sahifaga o‘tish"):
        expect(picker.rows).to_have_count(10)
        second = picker.modal.get_by_test_id("smt-pagination-page").filter(
            has_text=re.compile(r"^\s*2\s*$"), visible=True,
        )
        expect(second).to_have_count(1)
        picker.base.click(locator=second)
        expect(picker.rows).to_have_count(1)
        expect(picker.rows).to_contain_text(picker.prices[A])
    picker.change_price(B)
    picker.check_second_list()


def run_transfer(case):
    picker = Picker(case)
    picker.change_price(B)
    picker.transfer(B)


def run_remove_price(case):
    picker = Picker(case)
    picker.add(A)
    picker.change_price(B)
    picker.check_product(B, selected_qty=1)
    picker.remove(B)
    picker.check_second_list()


def run_remove_warehouse(case):
    picker = Picker(case)
    picker.add(A)
    picker.set_warehouse(1)
    picker.set_price(A)
    picker.check_product(A, 1)
    picker.remove(A, 1)
    picker.check_product(A, 1)


def run_joint_stock(case):
    picker = Picker(case)
    stock = STOCK[0][0]
    first_qty = 1
    remaining = stock - first_qty
    picker.add(A, qty=first_qty)
    picker.change_price(B)
    row = picker.check_product(B, selected_qty=first_qty)
    with allure.step(f"{remaining} dona erkin bo‘lganda {remaining + 1} dona kiritish rad etiladi"):
        quantity = row.locator('[data-smt-col-key="quantity"] input')
        picker.base.input(locator=quantity, value=str(remaining + 1), expect_value="", press_tab=True)
        expect(row.locator('[data-smt-col-key="sold_amount"]')).to_have_text(amount(0))
    with allure.step(f"Ikkinchi narxda qolgan {remaining} donani tanlash va jami {stock} donani tekshirish"):
        picker.add(B, qty=remaining, selected_qty=first_qty)
        picker.base.tab(name=re.compile("^Выбранные"), root=picker.modal)
        expect(picker.rows).to_have_count(2)
        picker.check_selected_row(A, first_qty)
        picker.check_selected_row(B, remaining)
        units = picker.row().locator('[data-smt-col-key="quantity"] input')
        total = sum(parse_amount(field.input_value()) for field in units.all())
        case.check("Ikki narxda tanlangan jami miqdor ombor qoldig‘iga teng", stock, total)


def run_remove_all(case):
    picker = Picker(case)
    picker.add(A)
    picker.add(A, sku=1)
    picker.change_price(B)
    picker.check_second_list(first_sku_selected=1)
    picker.remove(B, all_rows=True)
    picker.check_second_list()


def run_to_usd(case):
    Picker(case).currency(USD)


def run_to_uzs(case):
    Picker(case, USD).currency(A)


def run_currency_round_trip(case):
    picker = Picker(case)
    picker.currency(USD)
    picker.currency(A)


def run_mixed_currency(case):
    picker = Picker(case)
    picker.add(A)
    picker.clear("Тип цены")
    expect(picker.rows).to_have_count(0)
    picker.base.b_input(label="Тип цены", action="expect_empty", search_text=picker.prices[USD], root=picker.modal)
    picker.base.b_input(label="Тип цены", action="close", root=picker.modal)
    picker.selected()
    expect(picker.rows).to_have_count(1)


def run_usd_total(case):
    Picker(case, USD).transfer(USD)
