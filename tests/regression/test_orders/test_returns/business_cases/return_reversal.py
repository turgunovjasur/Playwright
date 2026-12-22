"""ORD-16. To‘liq qaytarishdagi ombor kirimi va mijoz avansining takrorlanmasligi."""
from decimal import Decimal

import allure
from playwright.sync_api import expect

from tests.regression.helpers.retry.reconcile import is_retry
from tests.regression.helpers.retry.state import RetryBlocked
from tests.regression.test_orders.helpers.discounts import parse_amount
from tests.regression.test_orders.helpers.flows.returns import (
    change_return_status, finish_return, open_return_from_order, open_return_view, save_return_draft,
)
from tests.regression.test_orders.helpers.flows.settlement_order import create_and_archive, verify_balances
from tests.regression.test_orders.helpers.flows.stock import read_stock
from tests.regression.test_orders.helpers.navigation import OrderPage

WAREHOUSE = "Основной склад"


def run_return_reversal(case):
    """1. Bitta sotilgan mahsulotni to‘liq qaytarish.
    2. Jo‘natish, ikki marta arxivlash va qoralamaga qaytarish.
    3. Har holatda hujjat IDsi, qarz, avans, ochiq summa va qoldiqni solishtirish.
    """
    if is_retry():
        raise RetryBlocked("Ikki qaytarish siklini oraliq holatdan qayta boshlash xavfli")
    page, base = case.page, OrderPage(case.page)
    amount = Decimal(7000)
    with allure.step("1 - Bir dona sotilgan mahsulot va aynan shu buyurtma bo‘yicha qarz"):
        base.navigate_to(tab="Продажа", name="Заказы")
        base.expect_page(heading="Заказы", url="order_list")
        verify_balances(case, debt=0, prepayment=0, debts={})
        source = create_and_archive(case, key="order", quantity=1, amount=amount, through_delivery=True)
        verify_balances(case, debt=amount, prepayment=0, debts={source: amount})
        archived = read_stock(case, WAREHOUSE)
        returned = dict(archived, physical=archived["physical"] + 1, available=archived["available"] + 1)
    # Qaytarish formasida TTN ko‘pi bilan 10 belgidan iborat.
    reference = "R" + case.reference[-9:]
    with allure.step("2 - To‘liq qaytarishda miqdor avtomatik to‘ldiriladi va tahrirlanmaydi"):
        open_return_from_order(page, order_id=source, client=case.client, warehouse=WAREHOUSE, partial=False)
        base.click(name="Далее →", exact=True)
        base.text("Кол-во заказа", "Кол-во возврата")
        row = base.grid(case.product)
        field = row.locator('[data-smt-col-key="quantity"] input:visible')
        expect(field).to_have_count(1)
        base.input(locator=field, expect_value="1")
        expect(field).not_to_be_editable()
        finish_return(page, reason=case.workflow["return_reason"]["name"], reference=reference, net_amount=amount)
        record = {"reference": reference, "source_order_id": source, "goods_quantity": 1,
                  "bonus_quantity": 0, "net_amount": str(amount), "state": "pending"}
        case.returns.append(record)
        case.checkpoint()
        record["id"] = save_return_draft(page)
        case.checkpoint()
    for step, status in enumerate(("Черновик", "Отправлено", "Архив", "Черновик", "Архив", "Черновик"), 3):
        with allure.step(f"{step} - {status} holatida hujjat, ombor va balansni tekshirish"):
            if step > 3:
                change_return_status(page, reference=reference, source_id=source, status=status)
            open_return_view(page, reference=reference, source_id=source, client=case.client,
                             status=status, net_amount=amount, return_id=record["id"])
            grid = page.locator("smt-table:visible").last
            expect(grid.locator(".smt-data-row")).to_have_count(1)
            saved = base.grid(case.product, root=grid)
            for column, value in (("quantity", 1), ("amount_with_margin", amount)):
                cell = saved.locator(f'[data-smt-col-key="{column}"]')
                case.check(f"Qaytarilgan mahsulot · {column}", value, parse_amount(cell.inner_text()))
            record["state"] = status
            case.checkpoint()
            case.check("Omborda faqat arxivlangan qaytarish hisoblanadi",
                       returned if status == "Архив" else archived, read_stock(case, WAREHOUSE))
            verify_balances(case, debt=amount, prepayment=amount if status == "Архив" else 0,
                            open_order=-amount if status == "Отправлено" else 0, debts={source: amount})
