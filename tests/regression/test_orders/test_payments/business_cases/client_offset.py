"""SCN-059. Yangi buyurtma, arxiv, naqd kirim va mijoz bo‘yicha hisob-kitob."""
from decimal import Decimal
import re
from urllib.parse import unquote, urlsplit

import allure
from playwright.sync_api import expect

from tests.regression.helpers.preparation.stock_guard import require_available
from tests.regression.helpers.retry.checkpoints import reuse, value, verified
from tests.regression.helpers.retry.reconcile import is_retry
from tests.regression.helpers.retry.state import RetryBlocked
from tests.regression.test_orders.helpers.discounts import parse_amount
from tests.regression.test_orders.helpers.flows.mixed_units import check_line
from tests.regression.test_orders.helpers.flows.order import (
    existing_order, open_new_order, open_order_summary, save_order_by_reference,
    select_order_client, select_order_product,
)
from tests.regression.test_orders.helpers.flows.settlement import (
    CURRENCY, change_order_status, post_cashin, read_settlement, verify_order_offset,
)
from tests.regression.test_orders.helpers.flows.settlement_order import verify_balances
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.shared.grid_columns import grid_columns
from tests.shared.tabs import named_tab

AMOUNT = Decimal("7000")
CASH = "Наличные деньги"


def run_create_order(case):
    """1. Boshlang‘ich saldo. 2. Avtomatik qiymatlar. 3. Bitta mahsulot. 4. Yangi buyurtma va kartasi."""
    page, base = case.page, OrderPage(case.page)
    with allure.step("1. Hisob-kitobdan oldin mijozning qarzi, avansi va ochiq buyurtmalari nol"):
        if not reuse("empty_client"):
            verify_balances(case, debt=0, prepayment=0, debts={})
            verified("empty_client")
    identity = existing_order(case)
    if not identity:
        require_available(case, 1, bonus_quantity=0)
        open_new_order(page)
        with allure.step("2. Sanalar, ish zonasi, shtat, savdo vakili va mijoz"):
            day = base.date()
            time = base.input(label="Дата заказа", expect_value=re.compile(rf"^{re.escape(day)} \d{{2}}:\d{{2}}$"),
                              return_value=True).strip()
            base.input(label="Дата отгрузки", expect_value=day)
            base.form_view(label="Торговый представитель", expect_value=f"natural_person-pw{case.code}")
            if case.workflow["client"].get("autofill"):
                base.b_input(label="Рабочая зона", expect_value=case.room)
                base.b_input(label="Штат", expect_value=case.staff)
            else:
                select_order_client(page, case.client, room=case.room, staff=case.staff)
            base.b_input(label="Клиент", expect_value=case.client)
        with allure.step("3. Asosiy ombordan bitta mahsulotni 7 000 so‘mga tanlash"):
            base.click(name="Далее", exact=True)
            row = select_order_product(page, case.product, case.price_type)
            base.b_input(label="Название", expect_value=case.product)
            base.input(label="Кол-во", value="1", press_tab=True, expect_value="1")
            expect(row.locator("[data-smt-col-key=price]")).to_have_text(re.compile(r"^\s*7\s*000\s*$"))
        open_order_summary(page, expected_total=AMOUNT)
        with allure.step("4. Yangi statusini o‘zgartirmasdan buyurtma qiymatlarini tekshirish"):
            base.b_input(label="Тип оплаты", value=CASH, clear=True)
            base.ui_select(label="Статус", expect_value="Новый")
            goods = page.locator("smt-table:visible").filter(has=page.get_by_text(case.product, exact=True))
            base.grid(case.product, "1", "7 000", root=goods)
            for label, expected in (("Клиент", case.client), ("Рабочая зона", case.room),
                                    ("Штат", case.staff), ("Дата заказа", time), ("Дата отгрузки", day)):
                base.form_view(label=label, expect_value=expected)
            base.input(label="Номер товарно-транспортной накладной", value=case.reference)
            value("order_day", day)
        identity = save_order_by_reference(page, case.reference)
    else:
        day = value("order_day")
        if not day:
            raise RetryBlocked("Saqlangan buyurtmaning asl sanasi topilmadi")
    case.remember_order(identity)
    case.workflow["order"] = {"id": identity, "reference": case.reference}
    case.checkpoint()
    with allure.step("5. Saqlangan buyurtma kartasidagi maydonlar va mahsulotni solishtirish"):
        for label, expected in (("ИД заказа", identity), ("Статус", "Новый"), ("Клиент", case.client),
                                ("Рабочая зона", case.room), ("Штат", case.staff), ("Тип оплаты", CASH),
                                ("Дата заказа", day), ("Дата отгрузки", day), ("Валюта", CURRENCY)):
            base.form_view(label=label, expect_value=expected)
        base.form_view(label="Сумма заказа", expect_value=str(AMOUNT), remove_spaces=True)
        check_line(case, case.product, case.price_type, quantity=1, price=AMOUNT, discount=0, net=AMOUNT)
    with allure.step("6. Ochiq buyurtma 7 000 so‘m, qarz va avans hali nol"):
        case.check("Yangi buyurtma saldosi",
                   {"debt": 0, "prepayment": 0, "open_order": AMOUNT, "booked_prepayment": 0, "balance": -AMOUNT},
                   read_settlement(page, case.client))


def run_archive_order(case):
    """1. Bevosita arxivlash. 2. Mijoz qarzi va buyurtma tafsilotlarini tekshirish."""
    identity = case.workflow["order"]["id"]
    change_order_status(case.page, identity, current="Новый", target="Архив")
    with allure.step("Arxivlangan buyurtmaning IDsi, qarzi va statusini tekshirish"):
        verify_balances(case, debt=AMOUNT, prepayment=0, debts={identity: AMOUNT}, debt_status="Архив")


def run_post_payment(case):
    """1. Qarzni tekshirish. 2. Kirimni o‘tkazish. 3. Qarz va avansni alohida tekshirish."""
    identity = case.workflow["order"]["id"]
    if not reuse("before_payment"):
        verify_balances(case, debt=AMOUNT, prepayment=0, debts={identity: AMOUNT})
        verified("before_payment")
    receipt = post_cashin(case.page, client=case.client, number=f"GP-{identity}", amount=AMOUNT,
                          order_id=identity, auto_offset=None, expected_balance=-AMOUNT)
    case.payments[:] = [receipt]
    case.checkpoint()
    with allure.step("To‘lovdan so‘ng qarz va avans alohida 7 000 so‘mdan"):
        verify_balances(case, debt=AMOUNT, prepayment=AMOUNT, debts={identity: AMOUNT})


def _select_offset_client(case, base):
    """Select the exact account. An unselected toolbar action would settle other clients too."""
    cols = grid_columns(base.page, {"client": "Клиент", "currency": "Валюта",
                                   "debt": "Задолженность", "advance": "Предоплата"}, search_name="Клиент")
    base.grid_controller(search=case.client)
    row = base.grid(case.client, CURRENCY, checkbox="row")
    expect(base.grid_cell(row, cols["client"])).to_have_text(case.client)
    expect(base.grid_cell(row, cols["currency"])).to_have_text(CURRENCY)
    expect(row.get_by_role("checkbox")).to_be_checked()
    amounts = [parse_amount(base.grid_cell(row, cols[key], return_value=True)) for key in ("debt", "advance")]
    case.check("Tanlangan mijozning qarzi va avansi", [AMOUNT, AMOUNT], amounts)


def _submit_offset(case, base, modal):
    """Only allow the UI to submit the selected client and currency once, without changing its payload."""
    page = base.page
    expected = {"person_ids": [case.client_id], "currency_ids": [str(case.baseline["currency_id_uzb"])]}
    submitted = False

    def offset_url(url):
        return unquote(urlsplit(url).path).endswith("/anor/mdeal/order/offset/offset_list$offset")

    def guard(route, request):
        nonlocal submitted
        payload = request.post_data_json if request.method == "POST" else None
        if submitted or not isinstance(payload, dict) or any(payload.get(k) != v for k, v in expected.items()):
            route.abort("blockedbyclient")
            return
        submitted = True
        route.fallback()  # Keep the regression retry journal in the request chain.

    page.route(offset_url, guard)
    try:
        with page.expect_request(lambda request: offset_url(request.url)) as pending:
            # Set the checkpoint in the test context, before the UI can send a write.
            value("offset_submitted", True)
            base.click(name="Подтвердить", exact=True, root=modal)
        response = pending.value.response()
        if not submitted:
            raise AssertionError("Hisob-kitob mijoz yoki valyuta IDsi mos kelmagani uchun yuborilmadi")
        if response is None or not response.ok:
            raise AssertionError("Hisob-kitob so‘roviga muvaffaqiyatli javob olinmadi")
        expect(modal).to_be_hidden()
    finally:
        page.unroute(offset_url, guard)


def _confirm_offset(case):
    with named_tab(case.page, "settlement") as page:
        base = OrderPage(page)
        with allure.step("Hisob-kitob uchun faqat shu mijozning so‘mdagi qatorini belgilash"):
            base.navigate_to(tab="Продажа", name="Взаиморасчеты с клиентами")
            base.expect_page(heading="Взаиморасчеты с клиентами", url="offset_list")
            _select_offset_client(case, base)
        with allure.step("Взаиморасчет oynasida bugungi sana va to‘rtta boshlang‘ich belgi"):
            base.click(name="Взаиморасчет 1", exact=True)
            modal = page.get_by_role("dialog").filter(
                has=page.get_by_role("heading", name="Взаиморасчет", exact=True)
            )
            base.expect_page(heading="Взаиморасчет", root=modal)  # navigation: same-url - Dialog on settlement list.
            base.date_picker(label="Дата взаиморасчета", date="today", auto_fill=True, root=modal)
            for label in ("с учетом консигнации", "по проекту", "по договору", "по типу оплаты"):
                base.checkbox(label=label, expect_checked=True, root=modal)
        with allure.step("Mijoz qarzini avans bilan yopish"):
            _submit_offset(case, base, modal)
            base.expect_page(heading="Взаиморасчеты с клиентами", url="offset_list")


def run_client_offset(case):
    """1. To‘lov va qarz. 2. Umumiy hisob-kitob. 3. Nol saldo va buyurtma tarixi."""
    identity = case.workflow["order"]["id"]
    if not (is_retry() and value("offset_submitted")):
        verify_balances(case, debt=AMOUNT, prepayment=AMOUNT, debts={identity: AMOUNT})
        _confirm_offset(case)
    with allure.step("Qarz va avans yopilishini hamda yagona hisob-kitobni tarixdan tekshirish"):
        verify_balances(case, debt=0, prepayment=0, debts={})
        offset_id = verify_order_offset(case, order_id=identity, amount=AMOUNT, match_installment=True)
        case.allocations[:] = [{"order_id": identity, "cashin_id": case.payments[0]["id"],
                                "offset_id": offset_id, "amount": str(AMOUNT), "state": "verified_in_history"}]
        case.checkpoint()
