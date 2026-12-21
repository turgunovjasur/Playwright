"""Smartup API biznes ssenariylari."""
import pytest

from . import test_01_inventory_balance as inventory_balance
from . import test_02_split_purchase_receipts as split_purchase_receipts
from . import test_03_sale_with_two_payments as sale_with_two_payments
from . import test_04_automatic_receipt as automatic_receipt
from . import test_05_cancel_reserved_order as cancel_reserved_order
from . import test_06_mixed_order_batch as mixed_order_batch
from . import test_07_repeat_order_status as repeat_order_status
from . import test_08_targeted_payment as targeted_payment
from . import test_09_reject_invalid_payment as reject_invalid_payment
from . import test_10_cancel_payment_offset as cancel_payment_offset
from . import test_11_stock_by_period as stock_by_period
from . import test_12_reject_invalid_documents as reject_invalid_documents
from . import test_13_customer_return as customer_return
from . import test_14_compare_order_exports as compare_order_exports
from . import test_15_update_delivery as update_delivery
from . import test_16_supplier_return as supplier_return
from . import test_17_update_cash_expense as update_cash_expense
from . import test_18_update_bank_expense as update_bank_expense
from . import test_19_change_warehouse_rooms as change_warehouse_rooms
from . import test_20_warehouse_movement as warehouse_movement
from . import test_21_update_writeoff as update_writeoff
from . import test_22_stocktaking as stocktaking
from . import test_23_transport_cost as transport_cost
from . import test_24_currency_lots as currency_lots
from . import test_25_branch_transfer as branch_transfer
from . import test_28_update_packaging as update_packaging
from . import test_30_price_history as price_history
from . import test_31_service_sale as service_sale
from . import test_35_change_customer_room as change_customer_room
from . import test_37_order_contract as order_contract
from . import test_40_update_return_reason as update_return_reason
from . import test_41_remove_order_from_route as remove_order_from_route
from . import test_53_currency_refresh as currency_refresh


pytestmark = pytest.mark.api_external


@inventory_balance.case
def test_01_inventory_balance(smartup):
    inventory_balance.run_inventory(smartup)


@split_purchase_receipts.case
def test_02_split_purchase_receipts(smartup):
    split_purchase_receipts.run_receipts(smartup)


@sale_with_two_payments.case
def test_03_sale_with_two_payments(smartup):
    sale_with_two_payments.run_sale(smartup)


@automatic_receipt.case
def test_04_automatic_receipt(smartup):
    automatic_receipt.run_automatic_receipt(smartup)


@cancel_reserved_order.case
def test_05_cancel_reserved_order(smartup):
    cancel_reserved_order.run_cancel(smartup)


@mixed_order_batch.case
def test_06_mixed_order_batch(smartup):
    mixed_order_batch.run_mixed_batch(smartup)


@repeat_order_status.case
def test_07_repeat_order_status(smartup):
    repeat_order_status.run_repeat_status(smartup)


@targeted_payment.case
def test_08_targeted_payment(smartup):
    targeted_payment.run_targeted_payment(smartup)


@reject_invalid_payment.case
def test_09_reject_invalid_payment(smartup):
    reject_invalid_payment.run_invalid_payment(smartup)


@cancel_payment_offset.case
def test_10_cancel_payment_offset(smartup):
    cancel_payment_offset.run_cancel_offset(smartup)


@stock_by_period.case
def test_11_stock_by_period(smartup):
    stock_by_period.run_stock_periods(smartup)


@reject_invalid_documents.case
def test_12_reject_invalid_documents(smartup):
    reject_invalid_documents.run_invalid_documents(smartup)


@customer_return.case
def test_13_customer_return(smartup):
    customer_return.run_customer_return(smartup)


@compare_order_exports.case
def test_14_compare_order_exports(smartup):
    compare_order_exports.run_order_lists(smartup)


@update_delivery.case
def test_15_update_delivery(smartup):
    update_delivery.run_delivery(smartup)


@supplier_return.case
def test_16_supplier_return(smartup):
    supplier_return.run_supplier_return(smartup)


@update_cash_expense.case
def test_17_update_cash_expense(smartup):
    update_cash_expense.run_cash(smartup)


@update_bank_expense.case
def test_18_update_bank_expense(smartup):
    update_bank_expense.run_bank(smartup)


@change_warehouse_rooms.case
def test_19_change_warehouse_rooms(smartup):
    change_warehouse_rooms.run_warehouse_rooms(smartup)


@warehouse_movement.case
def test_20_warehouse_movement(smartup):
    warehouse_movement.run_movement(smartup)


@update_writeoff.case
def test_21_update_writeoff(smartup):
    update_writeoff.run_writeoff(smartup)


@stocktaking.case
def test_22_stocktaking(smartup):
    stocktaking.run_stocktaking(smartup)


@transport_cost.case
def test_23_transport_cost(smartup):
    transport_cost.run_transport_cost(smartup)


@currency_lots.case
def test_24_currency_lots(smartup):
    currency_lots.run_currency_lots(smartup)


@branch_transfer.case
def test_25_branch_transfer(smartup):
    branch_transfer.run_branch_transfer(smartup)


@update_packaging.case
def test_28_update_packaging(smartup):
    update_packaging.run_packaging(smartup)


@price_history.case
def test_30_price_history(smartup):
    price_history.run_price_history(smartup)


@service_sale.case
def test_31_service_sale(smartup):
    service_sale.run_service_sale(smartup)


@change_customer_room.case
def test_35_change_customer_room(smartup):
    change_customer_room.run_customer_rooms(smartup)


@order_contract.case
def test_37_order_contract(smartup):
    order_contract.run_order_contracts(smartup)


@update_return_reason.case
def test_40_update_return_reason(smartup):
    update_return_reason.run_return_reason(smartup)


@remove_order_from_route.case
def test_41_remove_order_from_route(smartup):
    remove_order_from_route.run_route_orders(smartup)


@currency_refresh.case
def test_53_currency_refresh(api_state):
    currency_refresh.run_currency_refresh(api_state)
