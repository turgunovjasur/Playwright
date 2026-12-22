"""ORD-15. Bitta to‘lov va bitta o‘zaro hisob-kitobni teskari tartibda bekor qilish."""
import re
from decimal import Decimal
from urllib.parse import parse_qs, urlsplit

import allure
from playwright.sync_api import expect

from tests.regression.helpers.retry.reconcile import is_retry
from tests.regression.helpers.retry.state import RetryBlocked
from tests.regression.test_orders.helpers.flows.settlement import (
    CURRENCY, allocate_to_order, fill_cashin, read_settlement, verify_order_offset,
)
from tests.regression.test_orders.helpers.flows.settlement_order import create_and_archive, verify_balances
from tests.regression.test_orders.helpers.flows.stock import read_stock
from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.shared.grid_columns import grid_columns


def _payments(base):
    base.navigate_to(tab="Финансы", name="Оплаты от клиентов")
    base.expect_page(heading="Оплаты от клиентов", url="cashin_list")


def _select_payment(case, payment, posted):
    base = OrderPage(case.page)
    cols = grid_columns(case.page, {"number": "Номер оплаты", "posted": "Проведено"}, search_name="Номер оплаты")
    base.grid_controller(search=payment["number"])
    row = base.grid(payment["number"], case.client, click=True)
    expect(case.page.locator("smt-data-table:visible .smt-data-row")).to_have_count(1)
    expect(base.grid_cell(row, cols["number"])).to_have_text(payment["number"])
    expect(base.grid_cell(row, cols["posted"])).to_have_text(posted)


def _payment_view(case, payment):
    base = OrderPage(case.page)
    base.click(name="Просмотр", exact=True)
    base.expect_page(heading="Оплата от клиента / Просмотр", url="cashin_view")
    identity = parse_qs(urlsplit(case.page.url).query)["cashin_id"][0]
    base.form_view(label="ИД оплаты", expect_value=payment.get("id", identity))
    base.form_view(label="Номер оплаты", expect_value=payment["number"])
    base.form_view(label="Клиент", expect_value=case.client)
    base.form_view(label="Валюта", expect_value=CURRENCY)
    base.form_view(label="Сумма", expect_value=payment["amount"], remove_spaces=True)
    return identity


def _change_payment(case, payment, action, before, after):
    base = OrderPage(case.page)
    _payments(base)
    _select_payment(case, payment, before)
    base.click(name=action, exact=True)
    base.confirm_biruni(f"{action} {payment['number']}?")
    base.wait_for_loader()
    _select_payment(case, payment, after)
    case.check("To‘lov IDsi saqlandi", payment["id"], _payment_view(case, payment))
    payment["state"] = "posted" if after == "Да" else "draft"
    case.checkpoint()


def run_payment_reversal(case):
    """1. Arxivlangan buyurtma va avtomatik hisob-kitobsiz kirim qoralamasini ochish.
    2. To‘lovni o‘tkazish va bitta hisob-kitob bilan qarzni yopish.
    3. Hisob-kitobni, keyin to‘lovni bekor qilish va qoldiqlarni tekshirish.
    """
    if is_retry():
        raise RetryBlocked("Bekor qilingan kirim va hisob-kitob takroran o‘tkazilmaydi")
    page, base = case.page, OrderPage(case.page)
    amount = Decimal(14000)
    with allure.step("1 - Mijozning yagona qarzi va sotuvdan keyingi qoldiq"):
        base.navigate_to(tab="Продажа", name="Заказы")
        base.expect_page(heading="Заказы", url="order_list")
        verify_balances(case, debt=0, prepayment=0, debts={})
        source = create_and_archive(case, key="order", quantity=2, amount=amount, through_delivery=True)
        debts = {source: amount}
        verify_balances(case, debt=amount, prepayment=0, debts=debts)
        stock = read_stock(case, "Основной склад")
    payment = {"number": case.reference + "-PAY", "order_id": source, "amount": str(amount), "state": "pending"}
    case.payments.append(payment)
    case.checkpoint()
    with allure.step("2 - To‘lov qoralamasi qarz va avansga ta’sir qilmaydi"):
        _payments(base)
        fill_cashin(page, client=case.client, number=payment["number"], amount=amount, order_id=source)
        base.click(name="Сохранить", exact=True)
        base.confirm_biruni("Сохранить?")
        base.expect_page(heading="Оплата от клиента / Создание", url=re.compile(r"cashin(?:\+|%2[bB])add"))
        base.click(name="Закрыть", exact=True)
        base.expect_page(heading="Оплаты от клиентов", url="cashin_list")
        _select_payment(case, payment, "Нет")
        payment.update(id=_payment_view(case, payment), state="draft")
        case.checkpoint()
        verify_balances(case, debt=amount, prepayment=0, debts=debts)
    with allure.step("3 - O‘tkazilgan kirim faqat avansni oshiradi"):
        _change_payment(case, payment, "Провести", "Нет", "Да")
        verify_balances(case, debt=amount, prepayment=amount, debts=debts)
    with allure.step("4 - Avansni aynan shu buyurtmaga ajratib qarzni yopish"):
        read_settlement(page, case.client)
        allocation = {"order_id": source, "cashin_id": payment["id"], "amount": str(amount), "state": "pending"}
        case.allocations.append(allocation)
        case.checkpoint()
        allocate_to_order(case, order_id=source, amount=amount, remaining_debt=amount)
        verify_balances(case, debt=0, prepayment=0, debts={})
        allocation.update(id=verify_order_offset(case, order_id=source, amount=amount), state="posted")
        case.checkpoint()
    with allure.step("5 - Faqat tekshirilgan hisob-kitobni bekor qilish"):
        base.grid(allocation["id"], source, case.client, click=True)
        base.click(name="Отменить взаиморасчет", exact=True)
        base.confirm_biruni("Отменить?")
        base.wait_for_loader()
        base.grid(state="empty")
        allocation["state"] = "cancelled"
        case.checkpoint()
        verify_balances(case, debt=amount, prepayment=amount, debts=debts)
    with allure.step("6 - To‘lovni qoralamaga qaytarib qarz va omborni tekshirish"):
        _change_payment(case, payment, "Отменить", "Да", "Нет")
        verify_balances(case, debt=amount, prepayment=0, debts=debts)
        case.check("Kirim va hisob-kitob omborni o‘zgartirmadi", stock, read_stock(case, "Основной склад"))
