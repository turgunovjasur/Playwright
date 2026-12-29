"""Order tanlovi va import oynasida bir xil mahsulot, narx va ombor tekshiruvlari."""
import re

import allure
from playwright.sync_api import expect

from tests.test_orders.helpers.flows.order import open_new_order_goods, open_order_summary
from tests.test_orders.helpers.navigation import OrderPage
from tests.test_orders.setup_cases.picker_import import PRICES, STOCK


def amount(value):
    """Match thousands separators, but never accept a substring or a different amount."""
    digits = r"\s*".join(f"{value:,}".split(","))
    return re.compile(rf"^\s*{digits}(?:[.,]0+)?\s*$")


class OrderSelection:
    def __init__(self, case):
        self.case = case
        self.page = case.page
        self.base = OrderPage(case.page)
        self.goods = case.workflow["picker_goods"]
        self.prices = case.workflow["picker_prices"]
        self.warehouses = [item["name"] for item in case.workflow["two_warehouses"]["warehouses"]]
        open_new_order_goods(case)

    @property
    def rows(self):
        return self.modal.locator(".smt-data-row:visible")

    def row(self, sku=0):
        return self.rows.filter(has=self.page.get_by_text(self.goods[sku]["name"], exact=True))

    def clear(self, label):
        with allure.step(f"«{label}» qiymatini olib tashlash"):
            field = self.base.b_input(label=label, root=self.modal)
            expect(field).to_have_value(re.compile(r"\S"))
            trigger = field.locator("xpath=ancestor::smt-select-trigger[1]")
            self.base.click(locator=trigger.get_by_test_id("smt-select-trigger-icon"))
            expect(field).to_have_value("")

    def set_price(self, key):
        with allure.step(f"Narx turi — {self.prices[key]}"):
            self.base.b_input(label="Тип цены", value=self.prices[key], root=self.modal)

    def set_warehouse(self, index):
        with allure.step(f"Ombor — {self.warehouses[index]}"):
            self.clear("Склад")
            self.base.b_input(label="Склад", value=self.warehouses[index], root=self.modal)
            self.base.b_input(label="Тип цены", expect_value="", root=self.modal)

    def try_currency(self, key):
        """A2 may bind an empty modal to the first currency until it is closed."""
        target = self.prices[key]
        with allure.step(f"Boshqa valyuta narxini shu oynada qidirish — {target}"):
            self.base.b_input(label="Тип цены", action="search", search_text=target, root=self.modal)
            dropdown = self.page.locator(".cdk-overlay-container smt-select-dropdown:visible")
            if dropdown.get_by_text("Ничего не найдено", exact=True).is_visible():
                self.base.b_input(label="Тип цены", action="close", root=self.modal)
                return False
            self.base.click(locator=dropdown.get_by_text(target, exact=True))
            self.base.b_input(label="Тип цены", expect_value=target, root=self.modal)
            return True

    def check_product(self, key, warehouse=0, sku=0, *, imported=False, selected_qty=0):
        price = PRICES[key][sku]
        stock = STOCK[warehouse][sku]
        available = stock - selected_qty
        expected_stock = str(stock) if imported else f"{available}/{stock}"
        product = self.goods[sku]
        with allure.step(f"{product['code']} — {self.prices[key]}, narx {price}, qoldiq {expected_stock}"):
            row = self.row(sku)
            expect(row).to_have_count(1)
            expect(row).to_contain_text(self.prices[key])
            expect(row).to_contain_text(self.warehouses[warehouse])
            expect(row.locator('[data-smt-col-key="price"]')).to_have_text(amount(price))
            balance = amount(stock) if imported else re.compile(rf"^\s*{available}\s*/\s*{stock}\s*$")
            expect(row.locator('[data-smt-col-key="balance"]')).to_have_text(balance)
            return row

    def check_order(self, key, warehouse=0, qty=3):
        price = PRICES[key][0]
        with allure.step(f"Buyurtmada bitta qator va to‘g‘ri narx — {qty} × {price}"):
            rows = self.page.locator("smt-table:visible .smt-data-row")
            priced = rows.filter(has_text=re.compile("|".join(map(re.escape, self.prices.values()))))
            expect(priced).to_have_count(1)
            row = priced.filter(has_text=self.prices[key])
            expect(row).to_have_count(1)
            expect(row).to_contain_text(self.warehouses[warehouse])
            self.base.b_input(placeholder="Выберите...", root=row, expect_value=self.goods[0]["name"])
            self.base.input(locator=row.locator('[data-smt-col-key="quantity"] input'), expect_value=str(qty))
            expect(row.locator('[data-smt-col-key="price"]')).to_have_text(amount(price))
            expect(row.locator('[data-smt-col-key="sold_amount"]')).to_have_text(amount(price * qty))
            open_order_summary(self.page, expected_total=price * qty)
