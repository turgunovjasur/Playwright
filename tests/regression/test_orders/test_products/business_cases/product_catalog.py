"""TMZ-01 va TMZ-02. Yaratish, beshta mahsulot importi va ikki valyutadagi narxlar."""
import re

import allure
from openpyxl import Workbook, load_workbook
from playwright.sync_api import expect

from tests.regression.helpers.retry.reconcile import is_retry
from tests.regression.helpers.retry.state import RetryBlocked
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.shared.authorization import authorization
from utils.base_pages.auto_base_page import AutoBasePage
from utils.helper_utils import query_int_from_url

REQUIRED_COLUMNS = {
    "ИД", "Код", "Название", "Товар", "Продукция", "Сырьё", "Оборудование",
    "Ед. изм.", "Вес нетто", "Вес брутто", "Литр", "Статус",
}
VIEW = re.compile(r"^\s*ТМЦ\s+\(просмотр\)(?:\s*:\s*\S.*)?\s*$")


def _product(case, number):
    return {
        "name": f"TMZ-{number}-{case.reference}", "code": f"rg-{number}-{case.reference}",
        "measure": "шт", "sector": f"sector-pw{case.code}",
        "weight_netto": str(number * 100), "weight_brutto": str(number * 100 + 10),
        "volume": str(number * 100 + 20), "price_uzs": str(number * 5000), "price_usd": str(number * 5),
    }


def _open_catalog(base):
    base.navigate_to(tab="Справочники", name="ТМЦ")
    base.expect_page(heading="ТМЦ", url="anor/mr/product/inventory_list")


def _verify_card(case, product):
    base = OrderPage(case.page)
    with allure.step(f"{product['name']} mahsulotini kodi va nomidan topish"):
        for key in ("code", "name"):
            base.grid_controller(search=product[key])
            base.grid(product["code"], product["name"], product["measure"], "Активный", click=key == "name")
    with allure.step("Kartadagi ID, nom, kod, vazn va hajmni tekshirish"):
        base.click(name="Просмотреть", exact=True)
        base.expect_page(heading=VIEW, url="inventory_view?product_id=")
        product["id"] = query_int_from_url(case.page.url, "product_id")
        case.check("Mahsulot IDsi musbat", True, int(product["id"]) > 0)
        base.form_view(label="Код", expect_value=product["code"])
        base.form_view(label="Название", expect_value=product["name"])
        base.form_view(label="Тип ТМЦ", expect_value="Товар")
        for label, key in (("Вес нетто", "weight_netto"), ("Вес брутто", "weight_brutto"),
                           ("Литр/Дециметр куб", "volume")):
            value = re.compile(r"^\s*" + r"\s*".join(product[key]) + r"(?:[.,]0+)?\s*$")
            base.form_view(label=re.compile(rf"^\s*{re.escape(label)}\.?\s*:?\s*$"), expect_value=value)
    with allure.step("Tahrirda o‘lchov birligi va filial to‘plamini tekshirish"):
        base.click(name="Изменить", exact=True)
        base.expect_page(heading="ТМЦ (изменение)", url=re.compile(r"inventory(?:\+|%2[bB])edit"))
        base.b_input(label="Ед. изм.", expect_value=product["measure"])
        base.multiselect(label="Наборы ТМЦ", expect_value=product["sector"])
        base.click(name="Закрыть", exact=True)
        base.expect_page(heading=VIEW, url="inventory_view?product_id=")
    with allure.step("Mahsulot ro‘yxatiga qaytish"):
        base.click(name="Закрыть", exact=True)
        base.expect_page(heading="ТМЦ", url="inventory_list")


def _single_prices(case, product, *, verify):
    base = OrderPage(case.page)
    with allure.step("Mahsulotning ikkala valyutadagi narxini ochish"):
        base.grid_controller(search=product["code"])
        action = case.page.get_by_role("button", name="Установить цены", exact=True).filter(visible=True)
        base.grid(product["code"], product["name"], click=action.count() == 0)
        base.click(name="Установить цены", exact=True)
        base.expect_page(heading="ТМЦ (установка цен)", url="anor/mr/product/product_set_price")
        base.input(label="ТМЦ", expect_value=product["name"])
        table = case.page.get_by_text("Цена с НДС и акцизом", exact=True).filter(visible=True).locator(
            "xpath=ancestor::*[self::b-grid or self::b-pg-grid or self::table or self::smt-data-table or self::smt-table][1]"
        )
        for kind, key in (("UZB", "price_uzs"), ("USA", "price_usd")):
            row = base.grid(f"Price Type {kind}-pw{case.code}", root=table)
            field = base.grid_cell(row, 4).locator("input:visible")
            if verify:
                base.input(locator=field, expect_value=product[key])
            else:
                base.input(locator=field, value=product[key], press_tab=True)
    with allure.step("Tekshiruvdan keyin yopish" if verify else "Ikkala narxni saqlash"):
        if verify:
            base.click(name="Закрыть", exact=True)
        else:
            base.click(name="Сохранить", exact=True)
            base.confirm_biruni("Сохранить?")
        base.expect_page(heading="ТМЦ", url="inventory_list")


def run_create_product(case):
    """1. Filial to‘plamida yangi mahsulot ochish. 2. Kartani tekshirish. 3. Narxlarni qayta o‘qish."""
    if is_retry():
        raise RetryBlocked("Yaratilgan mahsulotni takroran saqlashga yo‘l qo‘yilmaydi")
    product, base = _product(case, 1), OrderPage(case.page)
    case.workflow["products"] = [product]
    case.checkpoint()
    with allure.step("1 - Mahsulot kodi band emasligini tekshirish"):
        _open_catalog(base)
        base.grid_controller(search=product["code"])
        base.grid(state="empty")
    with allure.step("2 - Filialda faol tovar yaratish"):
        base.click(name="Создать", exact=True)
        base.expect_page(heading="ТМЦ (создание)", url=re.compile(r"inventory(?:\+|%2[bB])add"))
        base.input(label="Код", value=product["code"])
        base.input(label="Название", value=product["name"])
        base.b_input(label="Ед. изм.", value=product["measure"], search_text="")
        base.multiselect(label="Наборы ТМЦ", expect_value=product["sector"])
        for label, checked in (("Активный", True), ("Товар", True), ("Продукция", False), ("Сырье", False)):
            base.checkbox(label=label, checked=checked)
        base.input(label="Вес нетто (кг)", value=product["weight_netto"])
        base.input(label="Вес брутто (кг)", value=product["weight_brutto"])
        base.input(label="Литр/Дециметр куб.", value=product["volume"])
    with allure.step("3 - Saqlangan mahsulotni ro‘yxatdan ochish"):
        base.click(name="Сохранить", exact=True)
        base.expect_page(heading="ТМЦ", url="inventory_list")
        _verify_card(case, product)
    _single_prices(case, product, verify=False)
    _single_prices(case, product, verify=True)


def _column_name(text):
    return re.sub(r"\s*\(?\*\)?\s*$", "", text.strip()).replace("Сырье", "Сырьё")


def _import_excel(page, base, products, directory):
    with allure.step("4 - Importning boshlang‘ich qatori va fayl ustunlarini tekshirish"):
        base.tab(name="Настройка")
        base.input(label="Начальная строка", expect_value="2")
        mappings = page.locator("smt-table:visible .smt-data-row")
        expect(mappings.first).to_be_visible()
        positions = {}
        for row in mappings.all():
            label = _column_name(row.locator('[data-smt-col-key="name"]').inner_text())
            field = row.locator('[data-smt-col-key="column_number"] input')
            positions[label] = base.input(locator=field, return_value=True)
        base.tab(name="Импорт")

    with allure.step("5 - Saytdan Excel shablonini yuklab olish"):
        directory.mkdir(parents=True, exist_ok=True)
        with page.expect_download() as download_info:
            base.click(name="Шаблон", exact=True)
        template_path = directory / "template.xlsx"
        upload_path = directory / "TMZ-2-3-4-5-6.xlsx"
        download_info.value.save_as(template_path)

    with allure.step("6 - Shablon ustunlarini solishtirib beshta yangi qator tayyorlash"):
        template = load_workbook(template_path, read_only=True, data_only=True)
        try:
            headers = tuple(cell.value for cell in next(template.active.iter_rows(min_row=1, max_row=1)))
            fields = [_column_name(value or "") for value in headers]
            if len(fields) != len(set(fields)) or not REQUIRED_COLUMNS.issubset(fields):
                raise AssertionError(f"ТМЦ shablonida ustunlar takrorlangan yoki yetishmaydi: {headers!r}")
            for number, name in enumerate(fields, 1):
                if positions.get(name) != str(number):
                    raise AssertionError(f"{name} ustuni shablonda {number}, sozlamada {positions.get(name)}")
        finally:
            template.close()
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "ТМЦ"
        sheet.append(headers)
        for product in products:
            values = {
                "Код": product["code"], "Название": product["name"], "Товар": "Y",
                "Продукция": "N", "Сырьё": "N", "Оборудование": "N", "Ед. изм.": product["measure"],
                "Вес нетто": int(product["weight_netto"]), "Вес брутто": int(product["weight_brutto"]),
                "Литр": int(product["volume"]), "Статус": "A",
            }
            sheet.append([values.get(field) for field in fields])
        workbook.save(upload_path)
        workbook.close()
        saved = load_workbook(upload_path, read_only=True, data_only=True)
        try:
            excel_rows = list(saved.active.values)
            if len(excel_rows) != len(products) + 1 or any(row[fields.index("ИД")] is not None for row in excel_rows[1:]):
                raise AssertionError("Excelda ortiqcha qator yoki mavjud mahsulot IDsi bor")
        finally:
            saved.close()
        allure.attach.file(str(upload_path), name="Besh mahsulot importi", extension="xlsx",
                           attachment_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    goods = page.locator("smt-table:visible").filter(has=page.locator('[data-smt-col-key="product_id"]'))
    errors = page.locator("smt-table:visible").filter(has=page.locator('[data-smt-col-key="items"]'))
    with allure.step("7 - Saqlashdan oldin har bir qator kodi, nomi va birligini tekshirish"):
        page.locator('input[type="file"][accept*=".xlsx"]').set_input_files(str(upload_path))
        base.click(name="Загрузить файл", exact=True)
        base.confirm_biruni(expected_text="Загрузить файл?")
        base.wait_for_loader()
        base.grid(state="empty", root=errors)
        rows = goods.locator(".smt-data-row")
        expect(rows).to_have_count(len(products))
        for row, product in zip(rows.all(), products, strict=True):
            for column, key in (("code", "code"), ("name", "name"), ("measure_short_name", "measure")):
                field = row.locator(f'[data-smt-col-key="{column}"] input')
                base.input(locator=field, expect_value=product[key])

    with allure.step("8 - Importni saqlash va xatolar jadvalini tekshirish"):
        base.click(name="Загрузить и сохранить", exact=True)
        base.confirm_biruni(expected_text="Вы действительно хотите загрузить и сохранить")
        base.expect_page(heading="ТМЦ (импорт)", url="anor/mr/product/inventory_import")
        base.grid(state="empty", root=goods)
        base.grid(state="empty", root=errors)

    with allure.step("9 - Importni yopish va ro‘yxatda beshta mahsulotni tekshirish"):
        base.click(name="Закрыть", exact=True)
        base.expect_page(heading="ТМЦ", url="inventory_list")
        for product in products:
            base.grid_controller(search=product["code"])
            base.grid(product["code"], product["name"], "Активный")


def _attach_products(base, products, sector):
    with allure.step("10 - Наборы ТМЦ ro‘yxatini ochish"):
        base.click(name="Наборы ТМЦ", role="link", exact=True)
        base.expect_page(heading="Наборы ТМЦ", url="anor/mr/sector_list")
        base.grid_controller(search=sector)

    with allure.step("11 - Tanlangan to‘plamga biriktirish formasini ochish"):
        base.grid(sector, click=True)
        base.click(name="Прикрепить", exact=True)
        base.expect_page(heading="Прикрепленные ТМЦ", url="anor/mr/sector_product_list")

    for product in products:
        with allure.step(f"12 - {product['name']} mahsulotini Доступные bo‘limidan biriktirish"):
            base.click(name="Доступные", exact=True)
            base.expect_page(heading="Доступные ТМЦ", url="anor/mr/sector_product_list")
            base.grid_controller(search=product["code"])
            base.grid(product["code"], product["name"], click=True)
            base.click(name="Прикрепить", exact=True)
            base.confirm_biruni(expected_text=f"Прикрепить ТМЦ {product['name']}?")
            base.wait_for_loader()
        with allure.step(f"13 - {product['name']} biriktirilganini tekshirish"):
            base.click(name="Прикрепленные", exact=True)
            base.expect_page(heading="Прикрепленные ТМЦ", url="anor/mr/sector_product_list")
            base.grid_controller(search=product["code"])
            base.grid(product["code"], product["name"])


def _bulk_prices(case, products, kind, currency, amount_key, *, verify):
    base = OrderPage(case.page)
    price_type = f"Price Type {kind}-pw{case.code}"
    with allure.step(f"{currency} narx turini topish"):
        base.navigate_to(tab="Справочники", name="Цены")
        base.expect_page(heading="Цены", url="price_type_list")
        base.grid_controller(search=price_type)
        base.grid(price_type, currency, click=True)
    with allure.step(f"{price_type} bo‘yicha beshta mahsulot narxini ochish"):
        base.click(name="Установка цен", exact=True)
        base.expect_page(heading=f"Установка цен: {price_type}({currency})", url="product_price?price_type_id=")
        for product in products:
            base.grid_controller(search=product["code"])
            row = base.grid(product["code"], product["name"])
            field = row.locator('[data-smt-col-key="sale_price"] input')
            if verify:
                base.input(locator=field, expect_value=product[amount_key])
            else:
                base.input(locator=field, value=product[amount_key], press_tab=True)
    with allure.step("Narxlar ro‘yxatiga qaytish"):
        if verify:
            base.click(name="Закрыть", exact=True)
            base.confirm_biruni("Сохранить внесенные изменения?", button_name="нет")
        else:
            base.click(name="Сохранить", exact=True)
            base.confirm_biruni("Сохранить?")
        base.expect_page(heading="Цены", url="price_type_list")


def run_import_products(case, page, directory):
    """1. Admin shablonidan beshta yangi mahsulot import qilish.
    2. Filialga biriktirish va kartalarni oddiy foydalanuvchi sifatida tekshirish.
    3. Har bir mahsulotning UZS va USD narxini saqlash va qayta o‘qish.
    """
    if is_retry():
        raise RetryBlocked("Bir xil faylni takroran import qilish bloklandi")
    products = [_product(case, number) for number in range(2, 7)]
    case.workflow["products"] = products
    case.checkpoint()
    admin = AutoBasePage(page)
    with allure.step("1 - Alohida oynada shu kompaniya administratori sifatida kirish"):
        authorization(page, who="admin")
        admin.switch_filial(name="Администрирование")
    with allure.step("2 - Yangi kodlarning har biri bo‘shligini tekshirish"):
        _open_catalog(admin)
        for product in products:
            admin.grid_controller(search=product["code"])
            admin.grid(state="empty")
    with allure.step("3 - ТМЦ import formasini ochish"):
        admin.action("Импорт", menu="Создать")
        admin.expect_page(heading="ТМЦ (импорт)", url="anor/mr/product/inventory_import")
    _import_excel(page, admin, products, directory)
    _attach_products(admin, products, products[0]["sector"])
    with allure.step("14 - Filial foydalanuvchisi sifatida import qilingan kartalarni ochish"):
        _open_catalog(OrderPage(case.page))
        for product in products:
            _verify_card(case, product)
        case.check("Beshta alohida mahsulot IDsi", 5, len({product["id"] for product in products}))
    for kind, currency, key in (("UZB", "Узбекский сум", "price_uzs"), ("USA", "Доллар США", "price_usd")):
        _bulk_prices(case, products, kind, currency, key, verify=False)
        _bulk_prices(case, products, kind, currency, key, verify=True)
