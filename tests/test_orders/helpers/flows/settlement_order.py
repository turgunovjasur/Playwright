"""Hisob-kitob testlari uchun arxiv order va klient balansi tekshiruvi."""
from decimal import Decimal
from urllib.parse import unquote, urlsplit
import allure
from tests.test_orders.helpers.flows.order import (
    expect_order_identity,
    fill_order_reference,
    select_order_client,
    existing_order,
    open_new_order,
    select_order_product,
    save_order_by_reference,
)
from tests.test_orders.helpers.flows.settlement import (
    allocate_to_order,
    post_cashin,
    read_settlement,
    read_debts,
    change_order_status,
)
from tests.runners.helpers.retry.checkpoints import decimal_map, reuse, value as retry_value
from tests.shared.grid_columns import column_index, grid_labels
from utils.base_pages.auto_base_page import AutoBasePage
from tests.runners.helpers.preparation.stock_guard import require_available


BALANCE_LABELS = {
    "debt": "Qarzdorlik", "prepayment": "Predoplata", "open_order": "Ochiq orderlar summasi",
    "booked_prepayment": "Bronlangan predoplata", "balance": "Balans",
}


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
            fill_order_reference(base, case.reference, "Черновик")
        identity = save_order_by_reference(page, case.reference)
    case.remember_order(identity)
    case.workflow[key] = {"id": identity, "amount": str(amount), "quantity": quantity}
    case.checkpoint()
    with allure.step("Saqlangan order ID, klient, valyuta, miqdor va summa"):
        expect_order_identity(base, identity, case.client)
        base.form_view(label="Валюта", expect_value="Узбекский сум")
        case.check("Saqlangan order jami", str(amount), base.form_view(label="Сумма заказа", return_value=True, remove_spaces=True))
        grid = page.locator("smt-table:visible").last
        headers = grid_labels(grid)
        row = base.grid(case.product, root=grid)
        case.check("Saqlangan mahsulot miqdori", str(quantity), base.grid_cell(row, column_index(headers, "Количество продажи"), return_value=True, remove_spaces=True))
    current = "Черновик"
    if through_delivery:
        for target in ("Новый", "В обработке", "В ожидании", "Отгружен", "Доставлен"):
            change_order_status(page, identity, current=current, target=target)
            current = target
    change_order_status(page, identity, current=current, target="Архив")
    return identity


def payment_baseline(case):
    page = case.page
    saved_baseline = retry_value("payment_baseline")
    if saved_baseline:
        before = decimal_map(saved_baseline["balances"])
        debts_before = decimal_map(saved_baseline["debts"])
    else:
        before = read_settlement(page, case.client)
        case.check("Boshlang'ich predoplata (so'm)", Decimal("0"), before["prepayment"])
        case.check("Boshlang'ich bronlangan predoplata (so'm)", Decimal("0"), before["booked_prepayment"])
        if before["prepayment"] != 0 or before["booked_prepayment"] != 0:
            raise AssertionError("Payment setup uchun predoplata va bronlangan predoplata 0 bo'lishi kerak; alohida klient setup case kerak.")
        debts_before = read_debts(case, settlement=before)
        retry_value("payment_baseline", {"balances": before, "debts": debts_before})
    return before, debts_before


def archive_balances(before, debts_before, order_id, amount):
    archived = {**before, "debt": before["debt"] + amount, "balance": before["balance"] - amount}
    debts = {**debts_before, order_id: amount}
    return archived, debts


def verify_archive(case, expected, expected_debts):
    archived = read_settlement(case.page, case.client)
    for key, value in expected.items():
        case.check(f"Order arxivlangandan keyin: {BALANCE_LABELS[key]} (so'm)", value, archived[key])
    if archived != expected:
        raise AssertionError(f"Archive balans: expected={expected}; actual={archived}")
    debts = read_debts(case, settlement=archived)
    case.check("Arxivdan keyingi order IDlari va qarzlari (so'm)", expected_debts, debts)
    if debts != expected_debts:
        raise AssertionError(f"Archive qarz IDlari/summalari noto'g'ri: {debts}")


def post_order_payment(case, order_id, amount, *, multiple=False):
    payment = {"number": f"{case.reference}-PAY", "state": "pending"}
    if not multiple:
        payment["order_id"] = order_id
    case.payments.append(payment)
    case.checkpoint()
    payment.update(post_cashin(
        case.page, client=case.client, number=payment["number"], amount=amount, order_id=order_id,
    ))
    payment["state"] = "posted"
    case.checkpoint()
    return payment


def verify_posted_payment(case, archived, debts, amount):
    page = case.page
    posted = read_settlement(page, case.client)
    expected = {**archived, "prepayment": amount, "balance": archived["balance"] + amount}
    for key, value in expected.items():
        case.check(f"Kirim o'tkazilgandan keyin: {BALANCE_LABELS[key]} (so'm)", value, posted[key])
    if posted != expected:
        raise AssertionError(f"Cashin balans: expected={expected}; actual={posted}")
    posted_debts = read_debts(case, settlement=posted)
    case.check("Avtomatik qarz yopishsiz kirimdan keyingi order qarzlari (so'm)", debts, posted_debts)
    if posted_debts != debts:
        raise AssertionError("Auto-offset o'chiq bo'lsa ham order qarzi o'zgardi")
    return expected["balance"]


def allocate_installment(case, order_id, payment, before, debts_before, *, installment, remaining):
    page = case.page
    # Ushbu o'qish listni ochadi; exact order detaili shundan tanlanadi.
    read_settlement(page, case.client)
    allocation = {"order_id": order_id, "cashin_id": payment["id"],
                  "amount": str(installment), "state": "pending"}
    case.allocations.append(allocation)
    case.checkpoint()
    allocate_to_order(case, order_id=order_id,
                      amount=installment, remaining_debt=remaining + installment)
    after = read_settlement(page, case.client)
    expected = {**before, "debt": before["debt"] + remaining,
                "prepayment": remaining, "balance": before["balance"]}
    for key, value in expected.items():
        case.check(f"{installment} so'm qarz yopilgandan keyin: {BALANCE_LABELS[key]} (so'm)", value, after[key])
    if after != expected:
        raise AssertionError(f"{installment} offsetdan keyin: expected={expected}; actual={after}")
    actual_debts = read_debts(case, settlement=after)
    expected_debts = {**debts_before, **({order_id: remaining} if remaining else {})}
    case.check(f"{installment} so'm to'lovdan keyingi order IDlari va qarzlari (so'm)", expected_debts, actual_debts)
    if actual_debts != expected_debts:
        raise AssertionError(f"Boshqa order qarzi o'zgardi yoki own qarz noto'g'ri: expected={expected_debts}; actual={actual_debts}")
    allocation["state"] = "verified_by_order_debt_and_balance"
    case.checkpoint()


def settle_installments(
    case, order_id, payment, before, debts_before, *, schedule, verify_step, check_turnover=None,
):
    """Reuse only verified allocations. Record each step after all scenario checks."""
    for step, (installment, remaining) in enumerate(schedule, start=8):
        stage = "payment_offset_verified:" + str(installment)
        if reuse(stage):
            continue
        with allure.step(f"{step} - Own orderga {installment} so'm ajratish; qolgan qarz {remaining}"):
            allocate_installment(
                case, order_id, payment, before, debts_before, installment=installment, remaining=remaining,
            )
            if check_turnover is not None:
                check_turnover(case, before["balance"])
            verify_step(stage)

    verify_payment_complete(case, before, debts_before)


def verify_payment_complete(case, before, debts_before):
    page = case.page
    with allure.step("Yakuniy holat: order qarzi yopiq, eski qarzlar va balans saqlangan"):
        final = read_settlement(page, case.client)
        case.check("Yakuniy klient balansi", before, final)
        case.check("Yakuniy boshqa order qarzlari", debts_before,
                   read_debts(case, settlement=final))
