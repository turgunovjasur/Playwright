"""Hisob-kitob testlari uchun arxiv order va klient balansi tekshiruvi."""
from decimal import Decimal
from urllib.parse import unquote, urlsplit
import allure
from utils.base_pages.auto_base_page import AutoBasePage
from tests.regression.helpers.preparation.stock_guard import require_available
from tests.regression.test_orders.helpers.flows.order import select_order_client, existing_order, open_new_order, select_order_product, save_order_by_reference
from tests.regression.test_orders.helpers.flows.settlement import read_settlement, read_debts, change_order_status


def verify_balances(case, *, debt, prepayment, debts, open_order=0, reserved_order_id=None, debt_status=None):
    actual = read_settlement(case.page, case.client)
    expected = {"debt": Decimal(debt), "prepayment": Decimal(prepayment),
                "open_order": Decimal(open_order), "booked_prepayment": Decimal(0),
                "balance": Decimal(prepayment) - Decimal(debt) - Decimal(open_order)}
    case.check("Klient balansi: qarz, avans, ochiq order, bronlangan avans, balans", expected, actual)
    case.check("Har bir orderning alohida qarzi", debts,
               read_debts(case, settlement=actual, reserved_order_id=reserved_order_id, expected_status=debt_status))


def create_and_archive(case, *, key, quantity, amount, select_room=False, lot=None,
                       warehouse="Основной склад", through_delivery=False):
    page, base = case.page, AutoBasePage(case.page)
    identity = existing_order(case)
    if not identity:
        require_available(case, quantity, bonus_quantity=0, warehouse=warehouse)
        if select_room:
            with page.expect_response(lambda r: unquote(urlsplit(r.url).path).endswith("/order+add:rooms")) as lookup:
                open_new_order(page)
            rooms = lookup.value.json()["data"]
            if len(rooms) != 1 or case.room not in rooms[0]:
                base.b_input(label="Рабочая зона", value=case.room, lookup_route="order+add:rooms")
        else:
            open_new_order(page)
        with allure.step(f"Order: {quantity} dona × 7 000 = {amount} so'm"):
            select_order_client(case.page, case.client, room=case.room, staff=case.staff)
            base.click(name="Далее", exact=True)
            goods_row = select_order_product(page, case.product, case.price_type, lot=lot, warehouse=warehouse)
            base.input(label="Кол-во", value=str(quantity), press_tab=True)
            if lot:
                base.text(lot, root=goods_row)
            base.click(name="Далее", exact=True)
            base.b_input(label="Тип оплаты", value="Наличные деньги", clear=True)
            if lot:
                lines = page.locator("smt-table:visible").filter(
                    has=page.locator('[data-smt-col-key="card_code"]')
                )
                base.grid(case.product, lot, str(quantity), str(amount), root=lines)
            base.input(label="ИТОГО", expect_value=str(amount))
            base.input(label="Сумма скидки/наценки", expect_value="0")
            base.input(label="Номер товарно-транспортной накладной", value=case.reference)
            base.ui_select(label="Статус", value="Черновик")
        identity = save_order_by_reference(page, case.reference)
    case.remember_order(identity)
    case.workflow[key] = {"id": identity, "amount": str(amount), "quantity": quantity}
    case.checkpoint()
    with allure.step("Saqlangan order ID, klient, valyuta, miqdor va summa"):
        base.form_view(label="ИД заказа", expect_value=identity)
        base.form_view(label="Клиент", expect_value=case.client)
        base.form_view(label="Валюта", expect_value="Узбекский сум")
        case.check("Saqlangan order jami", str(amount), base.form_view(label="Сумма заказа", return_value=True, remove_spaces=True))
        grid = page.locator("smt-table:visible").last
        headers = [x.strip() for x in grid.locator(".smt-grid-header [data-smt-col-key]").all_text_contents()]
        row = base.grid(case.product, root=grid)
        case.check("Saqlangan mahsulot miqdori", str(quantity), base.grid_cell(row, headers.index("Количество продажи"), return_value=True, remove_spaces=True))
    current = "Черновик"
    if through_delivery:
        for target in ("Новый", "В обработке", "В ожидании", "Отгружен", "Доставлен"):
            change_order_status(page, identity, current=current, target=target)
            current = target
    change_order_status(page, identity, current=current, target="Архив")
    return identity
