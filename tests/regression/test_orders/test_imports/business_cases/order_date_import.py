"""C01. Eski Заказы → Создать → Импорт по датам, bitta buyurtma sanasi va ikki yetkazish sanasi."""
from io import BytesIO
import re
from urllib.parse import urlsplit

import allure
from openpyxl import Workbook
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import expect

from scripts.meros_profile import is_meros
from tests.api.client import positive_id
from tests.regression.helpers.preparation.stock_guard import require_available
from tests.regression.helpers.retry.checkpoints import value
from tests.regression.helpers.retry.state import RetryBlocked
from tests.regression.test_orders.helpers.auth_recovery import RegressionSetupState
from tests.regression.test_orders.helpers.discounts import parse_amount
from tests.regression.test_orders.helpers.flows.mixed_units import check_line
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.shared.list_search import search_list_by_field
from tests.smoke.test_life_cycle.flow_order.flow_order_list import ORDER_VIEW_BUTTON_NAME
from utils.base_pages import UI_TIMEOUT_MS

ROUTE = "trade/tdeal/order/import_many"
DATE = "Дата доставки"
QUANTITY = "Количество заказа"
FIELDS = ("Рабочая зона", "Штат", "Клиент", "Склад", "ИД типа цены", "ТМЦ",
          "Тип ТМЦ", "Балансовый", QUANTITY, "Дата и время заказа", DATE)


def _workbook(case, catalog, state, delivery_dates):
    """Joriy ustun raqamlari, identifikator rejimlari va birinchi qatorga mos fayl tuzish."""
    page, base = case.page, OrderPage(case.page)
    rows = page.locator(".smt-data-row:visible")
    # A new API-setup operator has no saved Excel mapping. Reserve every
    # configured column, including optional fields outside this workbook.
    assigned = rows.locator('[data-smt-col-key="column_number"] input').evaluate_all(
        "inputs => inputs.map(input => input.value)"
    )
    used = {int(raw) for raw in assigned if raw.isdecimal()}
    free = (n for n in range(1, 16385) if n not in used)
    columns = {}
    for label in (*FIELDS, "Тип оплаты"):
        name_cell = page.locator('[data-smt-col-key="name"]').filter(
            has_text=re.compile(r"^\s*" + re.escape(label) + r"\s*\*?\s*(?:Заполнение.*)?\s*$")
        )
        editor = rows.filter(has=name_cell).locator('[data-smt-col-key="column_number"] input')
        expect(editor).to_have_count(1)
        raw = editor.input_value()
        if label == "Тип оплаты" and not raw:
            continue
        if not raw:
            number = next(free, None)
            if number is None:
                raise RetryBlocked("Excel importi uchun bo‘sh ustun qolmagan")
            raw = str(number)
            base.input(locator=editor, value=raw, press_tab=True)
            expect(editor).to_have_value(raw)
        if not raw.isdecimal() or not 1 <= int(raw) <= 16384 or int(raw) in columns.values():
            raise RetryBlocked(f"Import ustuni tanlanmagan yoki takrorlangan: {label} = {raw!r}")
        columns[label] = int(raw)
    start = int(base.input(label="Начальная строка", return_value=True))
    if not 1 <= start < 1048576:
        raise RetryBlocked("Ikkita ma’lumot qatori uchun boshlang‘ich satr yaroqsiz")
    baseline = case.baseline
    ids = {"Рабочая зона": baseline["room_id"], "Штат": baseline["robot_id"], "Клиент": case.client_id,
           "Склад": baseline["warehouse_id"], "ТМЦ": baseline["product_id"]}
    if "Тип оплаты" in columns:
        ids["Тип оплаты"] = baseline["payment_type_id"]
    codes = {"Рабочая зона": state.payload("room")["code"], "Штат": state.payload("robot")["code"],
             "Клиент": case.workflow["client"]["code"], "ТМЦ": catalog["goods"]["code"]}
    fields = {"ИД типа цены": int(baseline["price_type_id_uzb"]), "Тип ТМЦ": "G", "Балансовый": "Y",
              "Дата и время заказа": delivery_dates[0] + " 11:30:00"}
    for label, identity in ids.items():
        control = page.locator("smt-control").filter(has=page.get_by_text(label, exact=True))
        selected = control.locator('input[type="radio"]:checked')
        expect(selected).to_have_count(1)
        mode = selected.input_value()
        if mode == "id":
            fields[label] = int(identity)
            continue
        if mode != "code":
            raise RetryBlocked(f"{label}: QA yozuvi uchun alohida lokal kod tayyorlanmagan")
        if label == "Склад":
            codes[label] = state.user().model("anor/mkw/warehouse_view", warehouse_id=identity).get("code")
        if label == "Тип оплаты":
            payment = state.user().one("anor/mkr/payment_type_list:table", ["payment_type_id", "code"],
                                       filters=["payment_type_id", "=", identity])
            codes[label] = payment["code"]
        if not codes.get(label):
            raise RetryBlocked(f"Importda {label} kodi tanlangan, QA yozuvida kod bo‘sh")
        fields[label] = codes[label]

    records = [{**fields, DATE: delivery, QUANTITY: quantity}
               for delivery, quantity in zip(delivery_dates, (1, 3), strict=True)]
    return order_import_workbook(columns, start, records)


def order_import_workbook(columns, start, records):
    book = Workbook()
    try:
        sheet = book.active
        if start > 1:
            for label, column in columns.items():
                sheet.cell(start - 1, column, label)
        for index, record in enumerate(records):
            for label, item in record.items():
                sheet.cell(start + index, columns[label], item)
        buffer = BytesIO()
        book.save(buffer)
        return buffer.getvalue()
    finally:
        book.close()


def submit_order_import(base, button, action):
    page = base.page
    def received(response):
        return (response.request.method == "POST" and
                urlsplit(response.url).path.endswith("/" + ROUTE + ":" + action))

    with page.expect_response(received, timeout=UI_TIMEOUT_MS) as pending:
        base.click(name=button, exact=True)
        confirm = page.get_by_role("dialog").get_by_role("button", name=re.compile("^да$", re.I))
        error = page.get_by_role("dialog").filter(has=page.get_by_role("heading", name="Ошибка", exact=True))
        while not pending.is_done():
            try:
                confirm.or_(error).first.wait_for(state="visible", timeout=250)
            except PlaywrightTimeoutError:
                continue
            if error.is_visible():
                raise AssertionError(f"{button}: {error.inner_text()}")
            base.confirm_biruni()
            break
    response = pending.value
    if not response.ok:
        raise AssertionError(f"{button}: HTTP {response.status}")
    response.finished()


def _preview(case):
    page, base = case.page, OrderPage(case.page)
    def preview_grid(heading):
        header = page.locator(".smt-grid-header:visible").filter(has=page.get_by_text(heading, exact=True))
        expect(header).to_have_count(1)
        return header.locator("xpath=ancestor::*[self::smt-table or self::smt-data-table][1]")

    grid = preview_grid("ИД заказа")
    rows = grid.locator(".smt-data-row")
    expect(rows).to_have_count(2)
    expect(preview_grid("Ошибка").locator(".smt-data-row")).to_have_count(0)
    headings = [" ".join(s.split()) for s in grid.locator(".smt-grid-header [data-smt-col-key]").all_text_contents()]
    for label in ("ИД заказа", "Цена", QUANTITY):
        if headings.count(label) != 1:
            raise AssertionError(f"Import natijasida {label} ustuni yagona emas")
    orders = {}
    for row in rows.all():
        base.text(case.client, case.product, case.price_type, "Основной склад", root=row)
        identity = positive_id(base.grid_cell(row, headings.index("ИД заказа"), return_value=True, remove_spaces=True))
        raw_quantity = base.grid_cell(row, headings.index(QUANTITY), return_value=True)
        if not raw_quantity.strip():
            raise AssertionError(f"№{identity}: Excel yuklandi, lekin «{QUANTITY}» katagi bo‘sh")
        quantity = parse_amount(raw_quantity)
        price = parse_amount(base.grid_cell(row, headings.index("Цена"), return_value=True))
        case.check("Import qatoridagi narx", 1500, price)
        orders[str(quantity.normalize())] = identity
    case.check("Import qatorlaridagi miqdorlar", ["1", "3"], sorted(orders))
    case.check("Ikki alohida buyurtma IDsi", 2, len(set(orders.values())))
    return orders


def _client_orders(api, client_id):
    rows = api.table("trade/tdeal/order/order_list:table", ["deal_id", "person_id"],
                     filters=["person_id", "=", client_id])
    if any(str(row["person_id"]) != client_id for row in rows):
        raise AssertionError("Buyurtmalar ro‘yxatida klient filtri boshqa klientni ham qaytardi")
    return sorted(positive_id(row["deal_id"]) for row in rows)


def run_order_date_import(case, catalog, directory):
    """Ayni klientga Excelni bir marta saqlab, ikkala IDning sanasi va tovar qatorini qayta ochish."""
    base, page = OrderPage(case.page), case.page
    base.navigate_to(tab="Продажа", name="Заказы")
    base.expect_page(heading="Заказы", url="/trade/tdeal/order/order_list")
    state = RegressionSetupState(directory / "order-date-import-state.json", dict(case.baseline))
    try:
        api = state.user()
        prior = value("two_date_import_save")
        if prior is None:
            case.check("Importdan avval alohida klientda buyurtma yo‘q", [], _client_orders(api, case.client_id))
            require_available(case, 4)
            with allure.step("Eski Заказы ro‘yxatidan sanalar bo‘yicha importni ochish"):
                try:
                    base.action("Импорт по датам", menu="Создать")
                except AssertionError as error:
                    if is_meros(page.url):
                        options = page.get_by_role("menu").filter(visible=True).get_by_role("menuitem")
                        names = [name.strip() for name in options.all_inner_texts()]
                        if "Импорт" in names and "Импорт по датам" not in names:
                            raise AssertionError(
                                "Meros: «Создать» menyusida «Импорт по датам» mavjud emas. "
                                "Ko‘rinadigan buyruqlar: " + ", ".join(names)
                            ) from error
                    raise
                base.expect_page(heading="Заказ / Импорт", url="/a2/" + ROUTE)
                base.ui_select(label="Статус", expect_value="Черновик")
                today = base.input(label="Дата доставки по умолчанию", expect_value=re.compile(r"^\d{2}\.\d{2}\.\d{4}$"),
                                   return_value=True)
                dates = [today, base.date(today, days=1)]
                content = _workbook(case, catalog, state, dates)
            with allure.step("Bitta fayldagi 1 va 3 donani ikki yetkazish sanasiga yuklash"):
                allure.attach(content, name="Ikki yetkazish sanasi", extension="xlsx")
                page.locator('main input[type="file"]').set_input_files({
                    "name": "ikki-sana.xlsx", "mimeType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    "buffer": content,
                })
                expect(page.get_by_role("button", name="Удалить файл", exact=True)).to_be_visible()
                submit_order_import(base, "Загрузить файл", "import_file")
                orders = _preview(case)
                prior = value("two_date_import_save", {"dates": dates, "orders": orders})
                submit_order_import(base, "Сохранить", "save")
        dates, orders = prior["dates"], prior["orders"]
        for quantity, delivery in zip((1, 3), dates, strict=True):
            identity = orders[str(quantity)]
            with allure.step(f"№{identity}: {delivery} uchun {quantity} dona × 1 500 so‘m"):
                base.navigate_to(tab="Продажа", name="Заказы")
                base.expect_page(heading="Заказы", url="/trade/tdeal/order/order_list")
                search_list_by_field(base, "order_list", "person_name", case.client)
                rows = page.locator("smt-data-table:visible .smt-data-row")
                expect(rows).to_have_count(2)
                total = quantity * 1500
                amount_label = re.compile(r"^" + r"\s*".join(str(total)) + r"$")
                row = rows.filter(has=page.get_by_text(amount_label))
                expect(row).to_have_count(1)
                base.text(case.client, delivery, "Черновик", root=row)
                base.click(locator=row.get_by_text(amount_label))
                # The expanded action strip is the selected row's next sibling.
                actions = row.locator("xpath=following-sibling::*[1]")
                base.click(name=ORDER_VIEW_BUTTON_NAME, root=actions)
                base.expect_page(heading="Заказ / Просмотр", url="trade/tdeal/order/order_view")
                for label, expected in (("ИД заказа", identity), ("Статус", "Черновик"), ("Клиент", case.client),
                                        ("Дата заказа", dates[0]), ("Дата отгрузки", delivery)):
                    base.form_view(label=label, expect_value=expected)
                case.remember_order(identity)
                base.form_view(label="Сумма заказа", expect_value=str(total), remove_spaces=True)
                goods = page.locator("smt-table:visible").filter(has=page.get_by_text(case.product, exact=True))
                expect(goods.locator(".smt-data-row")).to_have_count(1)
                check_line(case, case.product, case.price_type, initial_quantity=quantity, quantity=quantity,
                           price=1500, discount=0, net=quantity * 1500)
    finally:
        state.close()
