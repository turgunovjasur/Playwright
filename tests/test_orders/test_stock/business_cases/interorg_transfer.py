"""Four units from an autotest branch to the receiving branch's main warehouse."""
from contextlib import closing, contextmanager
from dataclasses import replace
import re

import allure
from playwright.sync_api import expect

from tests.shared.inventory_routes import INVENTORY_TABLE
from tests.api.core.client import positive_id, require_fields
from tests.api.helpers.license import receiver_license
from tests.api.core.state import SetupState
from tests.runners.helpers.retry.checkpoints import value, verified, reuse
from tests.test_orders.helpers.navigation import OrderPage
from tests.shared.authorization import authorization
from tests.shared.nps_survey import handle_nps_survey
from tests.shared.config import browser_context_options
from tests.shared.navigation import open_form_from_list
from tests.shared.report_exports import dimension, export_rows, records
from tests.shared.warehouse_reports import check_movement_totals, check_report_balances, material_line, material_report

WAREHOUSE = "Основной склад"
SEND = "Межорг. перемещения: отправка"
RECEIVE = "Межорг. перемещения: прием"
VIEW = "Межорганизационные перемещения: прием (просмотр)"


@contextmanager
def open_sent_movements(base):
    base.navigate_to(tab="Склад", name=SEND)
    base.expect_page(heading=SEND, url="from_movement_list")


def receiving_page(browser, case):
    receiver = case.baseline["receiver"]
    branch = str(receiver["code"])
    with receiver_license(case.baseline, branch, receiver["user_id"]), browser.new_context(**browser_context_options()) as context:
        page = context.new_page()
        with allure.step("B operatori bilan kirish va qabul qiluvchi filialni tanlash"):
            handle_nps_survey(page, action="close")
            authorization(page, who="user", code=branch)
            base = OrderPage(page)
            base.switch_filial(name=f"filial-pw{branch}")
        base.navigate_to(tab="Склад", name=RECEIVE)
        base.expect_page(heading=RECEIVE, url="to_movement_list")
        yield page


@allure.step("Yangi tovarni qabul qiluvchi filialning ТМЦ to‘plamiga API orqali biriktirish")
def attach_receiver_product(case, branch, directory):
    product_id = positive_id(case.baseline["product_id"])
    product_filter = ["product_id", "=", product_id]
    columns = ["product_id", "name"]
    with closing(SetupState(directory / "receiver-catalog.json", case.baseline)) as state:
        head = state.admin(head_filial=True)
        filial = head.one("anor/mr/filial_list:table", ["filial_id"], filters=["name", "=", f"filial-pw{branch}"])
        recipient = head.use_filial(filial["filial_id"])
        sector = recipient.one("anor/mr/sector_list:table", ["sector_id", "name"],
                               filters=["name", "=", f"sector-pw{branch}"])
        head = state.admin(head_filial=True)
        route = "anor/mr/sector_product_list"
        query = {"sector_id": sector["sector_id"], "attached": "Y", "product_kind": "I"}
        if not head.table(route + ":inventories", columns, data=query, filters=product_filter):
            available = head.one(route + ":inventories", columns, data={**query, "attached": "N"},
                                 filters=product_filter)
            require_fields(available, product_id=product_id, name=case.product)
            head.call(route + "$attach", {"sector_id": sector["sector_id"], "product_ids": [product_id]})
        attached = head.one(route + ":inventories", columns, data=query, filters=product_filter)
        require_fields(attached, product_id=product_id, name=case.product)
        catalog = head.use_filial(filial["filial_id"]).one(INVENTORY_TABLE,
                                                           columns, filters=product_filter)
        case.check(f"{sector['name']} · B katalogidagi tovar", (product_id, case.product),
                   (str(catalog["product_id"]), catalog["name"]))


def prepare_recipient(case, data, browser, directory):
    receiver = case.baseline.get("receiver")
    if not receiver:
        raise ValueError("SCN-041 uchun data_store.json faylida receiver yo‘q. API setupni qayta bajaring.")
    branch = str(receiver["code"])
    attach_receiver_product(case, branch, directory)
    with receiving_page(browser, case) as page:
        rows = material_report(page, include_empty=True)
        header = next(i for i, row in enumerate(rows) if "Название" in row and WAREHOUSE in row)
        name_col = rows[header].index("Название")
        has_product = any(r[name_col] == case.product for r in rows[header + 3:])
        opening = material_line(rows, WAREHOUSE, case.product)["ИТОГО"] if has_product else 0
        case.check("Qabul qiluvchi filialda test mahsulotining ochilishi", 0, opening or 0)
    data.update(recipient=branch)


def movement_report(case, branch):
    base = OrderPage(case.page)
    base.navigate_to(tab="Склад", name="Конструктор отчетов по межорг. перемещениям")
    base.expect_page(url="anor/rep/mbi/mfm/movement")
    for field in ("Межорганизационное перемещение", "Со склада", "На склад", "Организация получателя", "Статус", "ТМЦ"):
        dimension(base, field)
    dimension(base, "Кол-во", "Значение")
    rows = records(export_rows(case.page, "EXCEL"),
                   ("ИД перемещения", "Со склада", "На склад", "Получатель", "Статус", "Название", "Кол-во", "Сумма"))
    own = [r for r in rows if r["Название"] == case.product]
    case.check("Guruh mahsulotiga bitta tashkilotlararo ko‘chirish", 1, len(own))
    doc = own[0]
    case.check("Yuboruvchi ombor, qabul qiluvchi filial, miqdor va summa",
               (WAREHOUSE, f"filial-pw{branch}", 4, 28000),
               (doc["Со склада"], doc["Получатель"], doc["Кол-во"], doc["Сумма"]))
    case.check("Ko‘chirish hujjatining IDsi", True, str(doc["ИД перемещения"]).isdigit())
    return doc


def check_main(case, qty, stage):
    check_report_balances(case, {WAREHOUSE: {"physical": qty, "booked": 0, "available": qty}}, stage)


def send_four(case, data):
    base = OrderPage(case.page)
    open_sent_movements(base)
    reference = "M" + case.reference[-8:]
    if not value("interorg_sent"):
        check_main(case, 10, "Yuborishdan oldin")
        open_sent_movements(base)
        with allure.step("Tashkilotlararo jo‘natmaga 4 dona kiritish"):
            open_form_from_list(case.page, heading="Межорганизационное перемещение: отправка (создание)",
                                url=re.compile(r"from_movement(?:%2[Bb]|\+)add"))
            base.b_input(label="Организация получателя", value="filial-pw" + data["recipient"], exact=False)
            base.b_input(label="Штат", value=case.staff)
            base.b_input(label="Со склада", value=WAREHOUSE)
            base.input(label="Номер товарно-транспортной накладной", value=reference)
            base.b_input(label="Тип цены", value=case.price_type)
            base.b_input(label="Тип оплаты", value="Наличные деньги")
            base.click(name="Далее", exact=True)
            base.b_input(label="Название", value=case.product)
            base.input(label="Кол-во", value="4", press_tab=True)
            base.click(name="Далее", exact=True)
            base.text("Отправлено")
            value("interorg_sent", reference)
            base.click(locator=case.page.get_by_role("button", name="Завершение", exact=True).last)
            base.confirm_biruni("Сохранить?")
            base.expect_page(heading=SEND, url="from_movement_list")
    doc = movement_report(case, data["recipient"])
    case.check("Yuborilgan hujjat statusi", "Отправлено", doc["Статус"])
    data.update(movement_id=str(doc["ИД перемещения"]), reference=reference)
    check_main(case, 6, "Yuborilgandan keyin")
    check_movement_totals(case, {"Межорганизационные перемещения в пути": 4})


def accept_transfer(case, data, page):
    identity = data["movement_id"]
    base = OrderPage(page)
    route = f"anor/mfm/to_movement_view?movement_id={identity}"
    if not reuse("interorg_accepted"):
        base.open_route(route, heading=VIEW)
        base.input(label="Номер товарно-транспортной накладной", expect_value=data["reference"])
        base.input(label="Организация-отправитель", expect_value=f"filial-pw{case.code}")
        base.click(name="Изменить статус", exact=True)
        base.click(role="menuitem", name="Принято", exact=True)
        base.confirm_biruni('Вы действительно хотите изменить статус на "Принято"?')
        verified("interorg_accepted")
    finish_receipt(case, data, page)


def receive_four(case, data, browser):
    with receiving_page(browser, case) as page:
        accept_transfer(case, data, page)
        delivery = replace(case, page=page)
        check_movement_totals(delivery, {"Межорг. перемещения: прием": 4, "Остаток на конец": 4})
        receiver_rows = material_report(page, include_empty=True)
    # The sender's old browser session may have expired while B held its seat.
    with browser.new_context(**browser_context_options()) as context:
        page = context.new_page()
        handle_nps_survey(page, action="close")
        authorization(page, who="user", code=case.code)
        check_sender_after_receipt(replace(case, page=page), data)
    # Read both branches while each has the seat, then compare the downloaded report.
    line = material_line(receiver_rows, WAREHOUSE, case.product)
    case.check("B · Материальный отчет · qoldiq, band, mavjud", (4, 0, 4),
               (line["ИТОГО"], line["Забронировано"], line["Доступный остаток"]))


def finish_receipt(case, data, page):
    base = OrderPage(page)
    identity = data["movement_id"]
    route = f"anor/mfm/to_movement_view?movement_id={identity}"
    if not value("interorg_posted"):
        base.open_route(route, heading=VIEW)
        base.click(name="Завершить", exact=True)
        base.expect_page(heading="Межорганизационное перемещение: прием", url="to_movement")
        base.input(label="Номер", expect_value=data["reference"])
        base.grid(case.product, "4", "28 000")
        base.b_input(label="Склад-получатель", value=WAREHOUSE)
        base.b_input(label="Тип оплаты получателя", value="Наличные деньги")
        value("interorg_posted", identity)
        base.click(name="Принять", exact=True)
        expect(page.get_by_role("button", name="Принять", exact=True)).to_be_hidden(timeout=60000)


def check_sender_after_receipt(case, data):
    sender = OrderPage(case.page)
    sender.navigate_to(tab="Склад", name=SEND)
    sender.expect_page(heading=SEND, url="from_movement_list")
    check_main(case, 6, "Qabuldan keyin yuboruvchida")
    check_movement_totals(case, {"Межорганизационные перемещения в пути": 0, "Остаток на конец": 6})
    doc = movement_report(case, data["recipient"])
    case.check("Qabul hisoboti avvalgi hujjat va qabul qiluvchi omborga bog‘langan",
               (data["movement_id"], WAREHOUSE), (str(doc["ИД перемещения"]), doc["На склад"]))
