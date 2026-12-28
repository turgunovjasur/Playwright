"""One unique client and one lot per independent order scenario."""
import allure

from tests.api.core.endpoints import orders
from tests.api.core.public_client import check, evidence, read_after_import
from tests.api.helpers.inventory import stock
from tests.api.helpers.receipts import prepare, receive_purchase
from tests.api.helpers.sale import change_status, draft, ledger, prepare_sale, verify_order


def stocked_sale(smartup):
    with allure.step("1 · Noyob mijoz, ombor tovari va 7 000 so‘mlik sotuv narxi"):
        prepared = prepare(smartup)
        sale = prepare_sale(smartup, prepared)
    receive_purchase(smartup, prepared, (10,))
    return prepared, sale


def check_reservation(external, prepared, sale, order_id, status, reserved):
    _, _, product, warehouse = prepared
    verify_order(external, prepared, sale, order_id, status)
    check("Jami va erkin qoldiq", stock(external, warehouse, product), (10, 10 - reserved))
    ledger(external, sale["client"], 0, 0)
    evidence("Buyurtma va qoldiq", order=order_id, status=status, total=10,
             reserved=reserved, free=10 - reserved, debt=0)


def reserve_four(external, prepared, sale):
    with allure.step("4 · Qoralama 4 dona tovarni hali band qilmaydi"):
        order_id = draft(external, prepared, sale)
        check_reservation(external, prepared, sale, order_id, "D", 0)
    with allure.step("5 · Yangi buyurtmada 4 dona band va 6 dona erkin"):
        change_status(external, order_id, "B#N")
        check_reservation(external, prepared, sale, order_id, "B#N", 4)
    return order_id


def check_only_order(external, sale, order_id):
    rows = read_after_import(
        lambda: external.rows(orders.order_export, "order", {"client_codes": [sale["client"]]}), bool,
    )
    check("Noyob mijozning barcha buyurtmalari", [str(row["deal_id"]) for row in rows], [order_id])


def prepare_reserved_order(smartup):
    _, external, _ = smartup
    prepared, sale = stocked_sale(smartup)
    order_id = reserve_four(external, prepared, sale)
    return external, prepared, sale, order_id


def prepare_new_order(api, smartup):
    prepared, sale = stocked_sale(smartup)
    identity = draft(api, prepared, sale)
    change_status(api, identity, "B#N")
    return prepared, sale, identity
