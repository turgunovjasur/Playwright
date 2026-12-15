"""Yangi 12% QQSli xizmat buyurtmasi va unga tegishli jurnal."""
import json
import os
import re
from decimal import Decimal
from urllib.parse import parse_qs, urlsplit

import allure
from playwright.sync_api import expect

from tests.api.client import positive_id
from tests.api.state import SetupState
from tests.regression.helpers.retry.checkpoints import value
from tests.regression.helpers.retry.reconcile import allow_absent_ui_write, is_retry
from tests.regression.test_orders.helpers.discounts import parse_amount
from tests.regression.test_orders.helpers.flows.order import open_order_summary, reopen_order_goods
from tests.regression.test_orders.helpers.flows.order_services import add_order_services
from tests.regression.test_orders.helpers.flows.settlement import change_order_status, search_order_by_id
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.regression.test_orders.setup_cases.margin import run_prepare_margin
from tests.regression.test_orders.test_payments.setup_cases.markup_operator import prepare_operator, posting_session
from tests.regression.test_orders.setup_cases.order_services import run_prepare_services
from tests.regression.test_orders.setup_cases.vat_draft import prepare_vat_draft, vat_fixture


def prepare_markup(page, baseline, data, directory):
    """1. QQSli QA filialini tekshirish. 2. Ustamani biriktirish. 3. Xizmat narxi."""
    branch = os.getenv("ORDER_VAT_BRANCH", "QA-Order-MIG-0412")
    prefix = os.getenv("ORDER_VAT_FIXTURE_CODE", "QAOM0412")
    state = SetupState(directory / "markup-branch.json", dict(baseline))
    local = dict(baseline)
    try:
        with allure.step("1 - QQSli filial, narx turi, to‘plam va ish zonasini aniqlash"):
            api = state.admin(head_filial=True)
            branch_id = api.one("anor/mr/filial_list:table", ["filial_id"], filters=["name", "=", branch])["filial_id"]
            if parse_amount(str(api.model("anor/mr/filial_view", filial_id=branch_id)["filial_vat_percent"])) != 12:
                raise AssertionError("Maxsus filialda 12% QQS kutilgan")
            local["filial_id"] = branch_id
            api.use_filial(branch_id)
            for route, column, suffix in (("anor/mrf/room_list", "room_id", "room"),
                                          ("anor/mr/sector_list", "sector_id", "sector"),
                                          ("anor/mkr/price_type_list", "price_type_id", "price")):
                row = api.one(route + ":table", [column, "name"], filters=["code", "=", prefix + "-" + suffix])
                local["price_type_id_uzb" if column == "price_type_id" else column] = positive_id(row[column])
                if column == "room_id":
                    room = row["name"]
    finally:
        state.close()
    with allure.step("QQSli filialda hujjat o‘tkaza oladigan yagona QA operatori"):
        data["markup_operator"] = prepare_operator(local, branch, room, directory)
    with allure.step("2 - Faqat QA filialida mavjud +20% ustamani tekshirish va biriktirish"):
        run_prepare_margin(page, local, data, directory, percent="20", markup_branch=(branch, room))
    with allure.step("3 - Alohida xizmatga 1 000 so‘mlik narx belgilash"):
        run_prepare_services(local, data, directory, count=1, unit_price=1000, as_admin=True)


def _journal(page, oid, client, directory):
    base = OrderPage(page)
    with allure.step(f"Buyurtma {oid} uchun arxivdagi provodkalarni ochish"):
        base.navigate_to(tab="Продажа", name="Архив заказов")
        base.expect_page(heading="Архив заказов", url="order_history_list")
        search_order_by_id(page, oid)
        base.grid(oid, client, click=True)
        with page.expect_popup() as popup:
            base.click(name="Проводки", exact=True)
    report = popup.value
    try:
        if parse_qs(urlsplit(report.url).query).get("deal_id") != [oid]:
            raise AssertionError("Jurnal buyurtma IDsi kartaga mos emas")
        expect(report.get_by_role("cell", name=f"Журнал документов: Заказ: {oid}")).to_be_visible()
        rows = report.get_by_role("row").filter(has=report.get_by_role("cell", name="4010", exact=True))
        expect(rows.first).to_be_visible()
        report.screenshot(path=directory / "4010.png", full_page=True)
        debits = []
        for row in rows.all():
            cells = row.get_by_role("cell").all_inner_texts()
            if cells[2].strip() == "4010":
                if cells[3].strip() != client:
                    raise AssertionError("4010 debetidagi mijoz buyurtmaga mos emas")
                debits.append(parse_amount(cells[-1]))
        if not debits:
            raise AssertionError("Bu buyurtmada 4010 debeti topilmadi")
        return debits
    finally:
        report.close()


def run_service_markup(page, baseline, data, directory):
    """1. Qoralama. 2. Tovar o‘rniga xizmat va ustama. 3. Arxivdagi 4010 debeti."""
    fixture = vat_fixture(baseline, directory)
    with posting_session(page, baseline, data["markup_operator"], directory):
        expect(page.get_by_text(fixture["branch"], exact=True).filter(visible=True).first).to_be_visible()
        _save_markup_draft(page, data, directory, fixture)


def _save_markup_draft(page, data, directory, fixture):
    base = OrderPage(page)
    # The posting operator only sees orders assigned to its own staff.
    fixture["ids"]["Штат"] = int(data["markup_operator"]["robot_id"])
    fixture["staff"] = "robot-pw" + data["markup_operator"]["code"]
    service, = data["services"]
    oid = value("markup_draft") or prepare_vat_draft(base, fixture, checkpoint="markup_draft")
    oid = positive_id(oid)
    preview = value("markup_preview")
    with allure.step("1 - Aynan shu yangi kartani ochish"):
        base.open_route(f"trade/tdeal/order/order_view?deal_id={oid}", heading="Заказ / Просмотр")
        base.form_view(label="ИД заказа", expect_value=oid)
        base.form_view(label="Клиент", expect_value=fixture["client"])
        status = base.form_view(label="Статус", return_value=True).strip()
        total = parse_amount(base.form_view(label="Сумма заказа", return_value=True))
    if status == "Черновик" and total == 1120:
        with allure.step("2 - Import qatorini olib, faqat xizmatni qoldirish"):
            reopen_order_goods(page)
            base.click(name="Удалить", exact=True, root=page.locator("smt-table:visible").first)
            expect(page.get_by_text(fixture["price_type"], exact=True).filter(visible=True)).to_have_count(0)
            add_order_services(page, fixture["price_type"], [(service, 1)])
            base.ui_select(label="Скидка/наценка", value="20")
            service_table = page.locator("smt-table:visible").first
            line = service_table.locator(".smt-data-row").first
            expect(line.locator('[data-smt-col-key="sold_amount"]')).to_have_text(re.compile(r"1\s*200"))
            page.screenshot(path=directory / "service-line.png")
            open_order_summary(page)
            preview = value("markup_preview", {
                "total": str(parse_amount(base.input(label="ИТОГО", return_value=True))),
                "margin": str(parse_amount(base.input(label="Сумма скидки/наценки", return_value=True))),
            })
            page.screenshot(path=directory / "service-preview.png")
            allure.attach(json.dumps(preview), "Yakunlashdagi summa", allure.attachment_type.JSON)
            if is_retry():
                allow_absent_ui_write("anor/mdeal/order/order+edit$save", identity={"deal_id": oid})
            base.click(name="Сохранить", exact=True)
            base.confirm_biruni("Сохранить?")
            base.expect_page(heading="Заказ / Просмотр", url="order_view")
    if status == "Черновик":
        base.form_view(label="ИД заказа", expect_value=oid)
        base.tab(name="Услуга")
        base.grid(service["name"], fixture["price_type"])
    data["markup_order"] = {"id": oid, "fixture": fixture, "preview": preview}


def run_markup_journal(page, baseline, data, directory):
    """1. Temporary session. 2. Archive the same draft and verify its journal."""
    order = data["markup_order"]
    with posting_session(page, baseline, data["markup_operator"], directory):
        _post_and_verify(page, directory, order["id"], order["fixture"], data["services"][0], order["preview"])


def _post_and_verify(page, directory, oid, fixture, service, preview):
    base = OrderPage(page)
    expect(page.get_by_text(fixture["branch"], exact=True).filter(visible=True).first).to_be_visible()
    change_order_status(page, oid, current="Черновик", target="Архив")
    with allure.step("3 - Arxiv kartasida xizmat narxi, miqdori, QQS va jami"):
        base.form_view(label="ИД заказа", expect_value=oid)
        base.form_view(label="Статус", expect_value="Архив")
        total = parse_amount(base.form_view(label="Сумма заказа", return_value=True))
        base.tab(name="Услуга")
        row = base.grid(service["name"], fixture["price_type"])
        amounts = {}
        for field in ("price", "quantity", "vat_amount", "sold_amount"):
            amounts[field] = parse_amount(row.locator(f'[data-smt-col-key="{field}"]').inner_text())
        page.screenshot(path=directory / "service-card.png")
    debits = _journal(page, oid, fixture["client"], directory)
    evidence = {"order_id": oid, "preview": preview, "service": amounts, "total": total, "debit_4010": debits}
    (directory / "markup.json").write_text(json.dumps(evidence, default=str))
    if (amounts["price"] != 1000 or amounts["quantity"] != 1 or amounts["vat_amount"] != Decimal("128.57")
            or amounts["sold_amount"] != total or total != Decimal(1000) * Decimal("1.20")):
        raise AssertionError(f"Xizmat yoki QQS mos emas: {amounts}, jami {total}, 4010 {debits}")
    if sum(debits) != total:
        raise AssertionError(f"№{oid} jami {total}, 4010 debetlari {debits}, farq {sum(debits) - total}")
