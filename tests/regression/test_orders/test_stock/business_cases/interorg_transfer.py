"""Four units from an autotest branch to the receiving branch's main warehouse."""
from contextlib import closing, contextmanager, nullcontext
from dataclasses import replace
import json
import os
import re

import allure
import pytest
from playwright.sync_api import expect

from tests.api.client import positive_id, require_fields
from tests.api.license import receiver_license
from tests.api.state import INTERORG_RECEIVER_PATH, SetupState
from tests.regression.helpers.retry.checkpoints import value, verified, reuse
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.shared.authorization import authorization
from tests.shared.config import browser_context_options
from tests.shared.navigation import open_form_from_list
from tests.shared.report_exports import dimension, export_rows, records
from tests.shared.warehouse_reports import check_movement_totals, check_report_balances, material_line, material_report

WAREHOUSE = "Основной склад"
SEND = "Межорг. перемещения: отправка"
RECEIVE = "Межорг. перемещения: прием"
VIEW = "Межорганизационные перемещения: прием (просмотр)"


def branch_button(page, code):
    return page.locator("header").get_by_role("button").filter(has=page.get_by_text(f"filial-pw{code}", exact=True))


@contextmanager
def receiving_page(browser, case, operator, branch, receiver_id=None):
    seat = receiver_license(case.baseline, branch, receiver_id) if receiver_id else nullcontext()
    with seat, browser.new_context(**browser_context_options()) as context:
        page = context.new_page()
        authorization(page, who="user", code=operator)
        base = OrderPage(page)
        if operator != branch:
            base.switch_filial(name=f"filial-pw{branch}")
        expect(branch_button(page, branch)).to_be_visible()
        base.navigate_to(tab="Склад", name=RECEIVE)
        base.expect_page(heading=RECEIVE, url="to_movement_list")
        yield page


def configured_receiver(baseline):
    branch = os.environ.get("S13_RECEIVER_CODE")
    user_id = os.environ.get("S13_RECEIVER_USER_ID")
    if branch or user_id:
        if not branch:
            raise ValueError("S13_RECEIVER_USER_ID bilan S13_RECEIVER_CODE ham kerak")
        return branch, user_id
    if not INTERORG_RECEIVER_PATH.is_file():
        return None, None
    receiver = json.loads(INTERORG_RECEIVER_PATH.read_text(encoding="utf-8"))
    require_fields(receiver, url=baseline["url"], company_code=baseline["company_code"])
    return str(receiver["code"]), positive_id(receiver["user_id"])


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
        catalog = head.use_filial(filial["filial_id"]).one("anor/mr/product/inventory_list:table",
                                                           columns, filters=product_filter)
        case.check(f"{sector['name']} · B katalogidagi tovar", (product_id, case.product),
                   (str(catalog["product_id"]), catalog["name"]))


def prepare_recipient(case, data, browser, directory):
    base = OrderPage(case.page)
    base.navigate_to(tab="Склад", name=SEND)
    base.expect_page(heading=SEND, url="from_movement_list")
    base.click(locator=branch_button(case.page, case.code))
    options = case.page.get_by_role("list", name="Организации").get_by_role("option")
    expect(options.first).to_be_visible()
    available = [s.strip().removeprefix("filial-pw") for s in options.all_inner_texts()
                 if re.fullmatch(r"filial-pw\d+", s.strip())]
    case.page.keyboard.press("Escape")
    branch, receiver_id = configured_receiver(case.baseline)
    branch = branch or next((n for n in available if n != case.code), None)
    if not branch or not branch.isdecimal() or branch == case.code:
        pytest.skip("BLOCKED: S13 uchun qabul qiluvchi test filiali kerak. Ikki filialga biriktirilgan operator "
                    "yoki litsenziyali test filialining S13_RECEIVER_CODE qiymati kerak.")
    operator = case.code if branch in available and not receiver_id else branch
    attach_receiver_product(case, branch, directory)
    with receiving_page(browser, case, operator, branch, receiver_id) as page:
        rows = material_report(page, include_empty=True)
        header = next(i for i, row in enumerate(rows) if "Название" in row and WAREHOUSE in row)
        name_col = rows[header].index("Название")
        has_product = any(r[name_col] == case.product for r in rows[header + 3:])
        opening = material_line(rows, WAREHOUSE, case.product)["ИТОГО"] if has_product else 0
        case.check("Qabul qiluvchi filialda test mahsulotining ochilishi", 0, opening or 0)
    data.update(recipient=branch, operator=operator, receiver_user_id=receiver_id)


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
    base.navigate_to(tab="Склад", name=SEND)
    base.expect_page(heading=SEND, url="from_movement_list")
    reference = "M" + case.reference[-8:]
    if not value("interorg_sent"):
        check_main(case, 10, "Yuborishdan oldin")
        base.navigate_to(tab="Склад", name=SEND)
        base.expect_page(heading=SEND, url="from_movement_list")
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


def receive_four(case, data, browser):
    identity = data["movement_id"]
    with receiving_page(browser, case, data["operator"], data["recipient"], data.get("receiver_user_id")) as page:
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
        delivery = replace(case, page=page)
        check_movement_totals(delivery, {"Межорг. перемещения: прием": 4, "Остаток на конец": 4})
        receiver_rows = material_report(page, include_empty=True)
    if data.get("receiver_user_id"):
        # The sender's old browser session may have expired while B held its seat.
        with browser.new_context(**browser_context_options()) as context:
            page = context.new_page()
            authorization(page, who="user", code=case.code)
            check_sender_after_receipt(replace(case, page=page), data)
    else:
        check_sender_after_receipt(case, data)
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
