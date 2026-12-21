"""One unique client and one lot per independent order scenario."""
import allure

from tests.api.core.client import positive_id, require_fields

from tests.api.methods import orders
from tests.api.core.public_client import check, evidence, read_after_import
from .inventory import stock
from .receipts import prepare, receive_purchase
from .sale import change_status, draft, ledger, order_data, prepare_sale, verify_order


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


def run_cancel(smartup):
    _, external, _ = smartup
    prepared, sale = stocked_sale(smartup)
    order_id = reserve_four(external, prepared, sale)
    with allure.step("6 · Bekor qilinganda hamma tovar bo‘shaydi, qarz qolmaydi"):
        change_status(external, order_id, "C")
        check_reservation(external, prepared, sale, order_id, "C", 0)


def check_only_order(external, sale, order_id):
    rows = read_after_import(
        lambda: external.rows(orders.order_export, "order", {"client_codes": [sale["client"]]}), bool,
    )
    check("Noyob mijozning barcha buyurtmalari", [str(row["deal_id"]) for row in rows], [order_id])


def run_mixed_batch(smartup):
    _, external, _ = smartup
    prepared, sale = stocked_sale(smartup)
    reference, _, product, warehouse = prepared
    with allure.step("4 · Bir so‘rovda to‘g‘ri va mavjud bo‘lmagan tovarli buyurtmalar"):
        valid = order_data(prepared, sale, status="B#N")
        invalid = order_data(prepared, sale, number=reference + "X", status="B#N")
        missing = "BAD" + reference
        invalid["order_products"][0]["product_code"] = missing
        successes = external.expect_rejection(
            orders.order_import, {"order": [valid, invalid]}, reference=invalid["external_id"],
            reason=rf"(товар|продукт|ТМЦ|product|номенклатур).*{missing}", accepted=1,
        )
        require_fields(successes[0], external_id=reference)
        order_id = positive_id(successes[0]["deal_id"])
    with allure.step("5 · Faqat bitta buyurtma, 4 dona band va qarz yo‘q"):
        check_only_order(external, sale, order_id)
        check_reservation(external, prepared, sale, order_id, "B#N", 4)


def run_repeat_status(smartup):
    _, external, _ = smartup
    prepared, sale = stocked_sale(smartup)
    order_id = reserve_four(external, prepared, sale)
    with allure.step("6 · «Новый» qayta yuborilganda ID va band miqdor saqlanadi"):
        check_only_order(external, sale, order_id)
        change_status(external, order_id, "B#N")
        check_only_order(external, sale, order_id)
        check_reservation(external, prepared, sale, order_id, "B#N", 4)
