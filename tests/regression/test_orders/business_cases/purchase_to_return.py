"""SCN-029. Xarid va kirim alohida. Barcha hujjatlar bitta SKU va filialga tegishli."""
from decimal import Decimal

import allure
from tests.shared.settlement_reports import check_client_turnover
from tests.shared.warehouse_reports import check_movement_totals
from tests.regression.test_orders.helpers.flows.sales_report import check_return_report

from tests.regression.helpers.retry.checkpoints import reuse, value, verified
from tests.regression.test_orders.helpers.flows.returns import (
    archive_return, fill_return_items, finish_return, open_return_from_order,
    open_return_view, save_return_draft,
)
from tests.regression.test_orders.helpers.flows.settlement import (
    post_cashin, verify_order_offset,
)
from tests.regression.test_orders.helpers.flows.settlement_order import create_and_archive, verify_balances
from tests.regression.test_orders.helpers.flows.stock import read_stock
from tests.regression.test_purchases.flows.receipts import WAREHOUSE, guard_submit, post_purchase, post_receipt


def _check_accounts(case, quantity, *, debt=0, advance=0, order_id=None):
    case.check("Omborda mavjud, band va erkin miqdor",
               {"physical": quantity, "booked": 0, "available": quantity},
               read_stock(case, WAREHOUSE))
    verify_balances(case, debt=debt, prepayment=advance,
                    debts={order_id: Decimal(debt)} if debt else {})


def run_purchase_to_return(case, *, paid=True):
    """1. Nol qoldiq va qarz. 2. Xarid. 3. Kirim. 4. Sotuv. 5. To‘lov. 6. Qaytarish."""
    supplier = case.workflow["purchase_supplier"]
    lot = "L" + case.reference[-8:]
    receipt = "I" + case.reference[-8:]
    reference = "R" + case.reference[-8:]
    with allure.step("1. Yangi mahsulot va mijozning boshlang‘ich hisobi"):
        if not reuse("opening"):
            _check_accounts(case, 0)
            verified("opening")

    with allure.step("2. Xarid 50 000 so‘m. Ombor va mijoz qarzi hali nol"):
        if reuse("purchase_checked"):
            purchase_number = value("purchase_number")
        else:
            purchase_number = value("purchase_number") or post_purchase(case, supplier, lot)
            case.check("Xarid raqami bor", True, bool(purchase_number))
            value("purchase_number", purchase_number)
            case.workflow.update(purchase_number=purchase_number, invoice=case.reference, lot=lot)
            _check_accounts(case, 0)
            verified("purchase_checked")

    with allure.step("3. Ombor kirimidan keyin 10 dona, qarz nol"):
        if not reuse("receipt_checked"):
            if not reuse("receipt_posted"):
                post_receipt(case, supplier, purchase_number, lot, receipt)
                verified("receipt_posted")
            case.workflow["receipt_number"] = receipt
            _check_accounts(case, 10)
            verified("receipt_checked")

    with allure.step("4. To‘rt dona sotuvdan keyin 6 dona va 28 000 so‘m qarz"):
        order_id = value("sale_id")
        if not reuse("sale_checked"):
            if not order_id:
                order_id = create_and_archive(case, key="sale_order", quantity=4, amount=28000, select_room=True)
                value("sale_id", order_id)
            _check_accounts(case, 6, debt=28000, order_id=order_id)
            verified("sale_checked")

    if paid and not reuse("payment_checked"):
        with allure.step("5. To‘lov shu buyurtmani yopadi, omborda 6 dona qoladi"):
            payment = post_cashin(case.page, client=case.client, number=case.reference + "-PAY",
                                  amount=Decimal(28000), order_id=order_id, auto_offset=True)
            case.payments[:] = [payment]
            offset = verify_order_offset(case, order_id=order_id, amount=28000)
            case.allocations[:] = [{"order_id": order_id, "cashin_id": payment["id"],
                                    "offset_id": offset, "amount": "28000"}]
            _check_accounts(case, 6)
            verified("payment_checked")

    with allure.step("6. Sotilgan partiyadan bir donani manba buyurtmaga qaytarish"):
        record = {"reference": reference, "source_order_id": order_id}
        case.returns[:] = [record]
        record["id"] = value("return_id")
        if not reuse("return_draft_checked"):
            if not record["id"]:
                open_return_from_order(case.page, order_id=order_id, client=case.client, warehouse=WAREHOUSE)
                allocations = fill_return_items(case.page, product=case.product, bonus_product=case.bonus_product,
                                                goods_quantity=1, bonus_quantity=0)
                case.check("Qaytarilgan xarid partiyasi va miqdori", [(lot, Decimal(1))],
                           [(item["card_code"], Decimal(item["quantity"])) for item in allocations])
                finish_return(case.page, reason=case.workflow["return_reason"]["name"],
                              reference=reference, net_amount=7000)
                record["id"] = save_return_draft(case.page)
                value("return_id", record["id"])
            open_return_view(case.page, reference=reference, source_id=order_id, client=case.client,
                             status="Черновик", net_amount=7000, return_id=record["id"])
            _check_accounts(case, 6, debt=0 if paid else 28000, order_id=order_id)
            verified("return_draft_checked")
        if not reuse("return_archived"):
            guard_submit("return_archive", reference)
            archive_return(case.page, reference=reference, source_id=order_id)
            verified("return_archived")
        open_return_view(case.page, reference=reference, source_id=order_id, client=case.client,
                         status="Архив", net_amount=7000, return_id=record["id"])
        _check_accounts(case, 7, debt=0 if paid else 28000, advance=7000, order_id=order_id)
    check_return_report(case, order_id, record["id"], sold=4, returned=1, price=7000)
    check_client_turnover(case, 7000 if paid else -21000)
    check_movement_totals(case, {"Поступления ТМЦ на склад": 10, "Реализовано": 4, "Возвраты заказов": 1, "Остаток на конец": 7})
