"""Arxivdan tiklash, bekor qilish va qoralamaga qaytarish. Abgular 1601–1617."""
from decimal import Decimal
from urllib.parse import parse_qs, urlsplit

from tests.shared.tabs import named_tab

from tests.regression.helpers.retry.checkpoints import reuse, verified
from tests.regression.test_orders.helpers.flows.mixed_units import open_saved
from tests.regression.test_orders.helpers.flows.order_status import cancel_order, restore_order
from tests.regression.test_orders.helpers.flows.settlement import change_order_status, read_debts, read_settlement
from tests.regression.test_orders.helpers.flows.stock import read_stock
from tests.regression.test_orders.helpers.flows.settlement_order import verify_balances


def check_stock(case, catalog, *, sold, reserved):
    for kind, quantity in (("goods", Decimal("2.5")), ("bonus", Decimal(1))):
        initial = catalog["opening_stock"][kind]
        physical = Decimal(initial["physical"]) - quantity * sold
        booked = Decimal(initial["booked"]) + quantity * reserved
        actual = read_stock(case, "Основной склад", product_id=catalog[kind]["id"])
        case.check(f"{catalog[kind]['name']} ombordagi qoldig‘i va rezervi",
                   {"physical": physical, "booked": booked, "available": physical - booked}, actual)


def run_forward(case, current, target):
    order = case.workflow["mixed_order"]
    change_order_status(case.page, order["id"], current=current, target=target)
    open_saved(case, order, status=target).form_view(label="Сумма заказа", expect_value="3750", remove_spaces=True)


def run_archive(case):
    oid = case.workflow["mixed_order"]["id"]
    if not reuse("delivered_before_archive"):
        run_forward(case, "Отгружен", "Доставлен")
        verify_balances(case, debt=0, prepayment=0, open_order=3750, debts={}, reserved_order_id=oid)
        verified("delivered_before_archive")
    run_forward(case, "Доставлен", "Архив")
    with named_tab(case.page, "settlement") as page:
        balances = read_settlement(page, case.client)
        case.check("Arxivda ochiq buyurtma summasi qarzga o‘tdi", {
            "debt": Decimal(3750), "prepayment": Decimal(0), "open_order": Decimal(0),
            "booked_prepayment": Decimal(0), "balance": Decimal(-3750),
        }, balances)
        case.check("Qarz ro‘yxatida aynan shu order", {oid: Decimal(3750)},
                   read_debts(case, settlement=balances))
        url = urlsplit(page.url)
        params = parse_qs(url.query)
        case.check("Qarz detalidagi klient va valyuta",
                   ([str(case.workflow["client"]["person_id"])], [str(case.baseline["currency_id_uzb"])]),
                   (params.get("person_id"), params.get("currency_id")))


def run_restore(case, *, current):
    order = case.workflow["mixed_order"]
    restore_order(case, order, amount=3750, current=current)
    from_archive = current == "Архив"
    verify_balances(case, debt=0, prepayment=0, debts={}, open_order=3750 if from_archive else 0,
                    reserved_order_id=order["id"] if from_archive else None)


def run_cancel(case, catalog):
    order = case.workflow["mixed_order"]
    cancel_order(case.page, order_id=order["id"], client=case.client, amount="3750")
    open_saved(case, order, status="Отменен")
    verify_balances(case, debt=0, prepayment=0, debts={})
    check_stock(case, catalog, sold=0, reserved=0)
