"""I01–I15. Mijoz sozlamalarini saqlagan holda real Excel bilan import tekshiruvlari."""
from contextlib import contextmanager
from io import BytesIO
import re

import allure
from openpyxl import Workbook
from playwright.sync_api import expect

from tests.test_orders.helpers.flows.order_goods_import import WORKBOOK_MAPPING, goods_import_settings
from tests.test_orders.helpers.flows.picker_import import OrderSelection
from tests.test_orders.setup_cases.picker_import import A, B, OFF_BALANCE_SKU, STOCK, USD

NO_PRICE = re.compile("Не установлена цена", re.I)
NO_STOCK = re.compile("Недостаточн.*остатк", re.I)
TRANSFER = "Добавить выбранные поля"


class GoodsImport(OrderSelection):
    def __init__(self, case, *, sku=0, qty=3, include_off_balance=False):
        super().__init__(case)
        self.sku = sku
        self.qty = qty
        book = Workbook()
        try:
            book.active.append([self.goods[sku]["code"], "Y", None, None, None, qty])
            if include_off_balance:
                book.active.append([self.goods[OFF_BALANCE_SKU]["code"], "N", None, None, None, qty])
            buffer = BytesIO()
            book.save(buffer)
            self.content = buffer.getvalue()
        finally:
            book.close()
        allure.attach(self.content, "Yuklanadigan mahsulotlar", extension="xlsx")

    @contextmanager
    def open(self, key=A):
        with goods_import_settings(self.case, WORKBOOK_MAPPING, price_type=self.prices[key]) as modal:
            self.modal = modal
            yield

    def upload(self):
        with allure.step(f"Excel — {self.goods[self.sku]['code']} dan {self.qty} dona"):
            self.modal.locator('input[type="file"]').set_input_files({
                "name": "order.xlsx", "buffer": self.content,
                "mimeType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            })
            self.base.click(name="Загрузить файл", exact=True, root=self.modal)
            self.base.confirm_biruni("Загрузить выбранный файл?")

    def valid(self, key, warehouse=0):
        self.upload()
        row = self.check_product(key, warehouse, self.sku, imported=True)
        expect(self.rows).to_have_count(1)
        expect(row.get_by_text("Балансовый", exact=True)).to_be_visible()
        expect(row.locator('[data-smt-col-key="quantity"] input')).to_have_value(str(self.qty))
        expect(self.modal.get_by_role("button", name=TRANSFER, exact=True)).to_be_enabled()

    def blocked(self):
        expect(self.modal.get_by_role("button", name=TRANSFER, exact=True)).to_be_hidden()

    def missing_price(self, *skus):
        self.upload()
        with allure.step("Narxsiz har bir Excel qatori uchun raqam va mahsulot nomi bilan xato chiqadi"):
            errors = self.rows.filter(has_text=NO_PRICE)
            expect(errors.first).to_be_visible()
            self.base.wait_for_loader()
            self.blocked()
            numbers = errors.locator('[data-smt-col-key="row_id"]').all_inner_texts()
            self.case.check("Xatoda ko‘rsatilgan Excel qatorlari",
                            [str(i + 1) for i in range(len(skus))], sorted(n.strip() for n in numbers))
            expect(self.rows).to_have_count(len(skus))
            for number, sku in enumerate(skus, 1):
                row = errors.filter(has_text=self.goods[sku]["name"])
                expect(row.locator('[data-smt-col-key="row_id"]')).to_have_text(str(number))

    def empty(self):
        with allure.step("Avvalgi fayldan qator yoki xato qolmaganini tekshirish"):
            expect(self.rows).to_have_count(0)
            self.blocked()

    def change_price(self, key):
        self.clear("Тип цены")
        self.set_price(key)
        self.empty()

    def change_both(self, key):
        self.valid(A)
        self.set_warehouse(1)
        self.empty()
        self.set_price(key)
        self.valid(key, 1)

    def transfer(self, key, warehouse=0, *, expected_qty=None):
        self.base.click(name=TRANSFER, exact=True, root=self.modal)
        expect(self.page.get_by_role("heading", name="Заказ (импорт ТМЦ)", exact=True)).to_be_hidden()
        self.check_order(key, warehouse, self.qty if expected_qty is None else expected_qty)

    def currency(self, first, second, *, reload):
        with self.open(first):
            self.valid(first)
            self.change_price(second)
            if reload:
                self.valid(second)


def run_price_reset(case):
    form = GoodsImport(case)
    with form.open():
        form.valid(A)
        form.change_price(B)


def run_price_reload(case):
    form = GoodsImport(case)
    with form.open():
        form.valid(A)
        form.change_price(B)
        form.valid(B)


def run_round_trip(case):
    form = GoodsImport(case)
    with form.open():
        form.valid(A)
        for key in (B, A):
            form.change_price(key)
            form.valid(key)


def run_warehouse_reset(case):
    form = GoodsImport(case)
    with form.open():
        form.valid(A)
        form.set_warehouse(1)
        form.empty()


def run_warehouse_reload(case):
    form = GoodsImport(case)
    with form.open():
        form.change_both(A)


def run_both_filters(case):
    form = GoodsImport(case)
    with form.open():
        form.change_both(B)


def run_missing_price(case):
    form = GoodsImport(case, sku=1, include_off_balance=True)
    with form.open(B):
        form.missing_price(1, OFF_BALANCE_SKU)


def run_excess(case):
    available = STOCK[0][0]
    form = GoodsImport(case, qty=available + 1)
    with form.open():
        form.upload()
        with allure.step("Yetishmagan miqdor haqida ogohlantirish va faqat mavjud qoldiq"):
            warning = form.rows.filter(has_text=NO_STOCK)
            expect(warning).to_have_count(1)
            expect(warning).to_contain_text(form.goods[0]["name"])
            expect(warning).to_contain_text(f"Требуемое количество {form.qty}")
            expect(warning).to_contain_text(f"Количество остатков {available}")
            expect(warning.locator('[data-smt-col-key="row_id"]')).to_have_text("1")
            row = form.check_product(A, imported=True)
            expect(row.locator('[data-smt-col-key="quantity"] input')).to_have_value(str(available))
            expect(form.rows).to_have_count(2)
    form.transfer(A, expected_qty=available)


def run_error_reset(case):
    form = GoodsImport(case, sku=1)
    with form.open(B):
        form.missing_price(1)
        with allure.step("Narxni almashtirgandan keyin, faylni qayta yuklashdan oldingi holat"):
            form.clear("Тип цены")
            form.set_price(A)
            form.base.wait_for_loader()
            form.blocked()
            previous = form.rows.all_inner_texts()
            if previous:
                allure.attach(form.modal.screenshot(), "Yangi narx tanlangach qolgan qatorlar",
                              allure.attachment_type.PNG)
        with allure.step("Shu mahsulotni yangi narxda qayta yuklash va avvalgi xato izini tekshirish"):
            form.valid(A)
            case.check("Qayta yuklashdan oldin eski xatolar tozalangan", [], previous)


def run_transfer(case):
    form = GoodsImport(case)
    with form.open():
        form.change_both(B)
    form.transfer(B, 1)


def run_to_usd(case):
    GoodsImport(case).currency(A, USD, reload=False)


def run_to_uzs(case):
    GoodsImport(case).currency(USD, A, reload=True)


def run_currency_reload(case):
    GoodsImport(case).currency(A, USD, reload=True)


def run_missing_usd(case):
    form = GoodsImport(case, sku=3)
    with form.open(USD):
        form.missing_price(3)


def run_usd_total(case):
    form = GoodsImport(case)
    with form.open(USD):
        form.valid(USD)
    form.transfer(USD)
