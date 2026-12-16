"""One unique client and one lot per independent order scenario."""
import allure

from tests.api.client import positive_id, require_fields

from .client import check, evidence
from .inventory import stock, verify_web_stock
from .receipts import confirm_stock, prepare, receive_purchase
from .sale import ORDER, change_status, draft, ledger, order_data, prepare_sale, verify_order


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


def run_cancel(smartup, open_web):
    _, external, _ = smartup
    prepared, sale = stocked_sale(smartup)
    order_id = reserve_four(external, prepared, sale)
    with allure.step("6 · Bekor qilinganda hamma tovar bo‘shaydi, qarz qolmaydi"):
        change_status(external, order_id, "C")
        check_reservation(external, prepared, sale, order_id, "C", 0)
    confirm_stock(open_web(), prepared, 10)


def check_only_order(external, sale, order_id):
    rows = external.rows(ORDER + "$export", "order", {"client_codes": [sale["client"]]})
    check("Noyob mijozning barcha buyurtmalari", [str(row["deal_id"]) for row in rows], [order_id])


def run_mixed_batch(smartup, open_web):
    _, external, _ = smartup
    prepared, sale = stocked_sale(smartup)
    reference, _, product, warehouse = prepared
    with allure.step("4 · Bir so‘rovda to‘g‘ri va mavjud bo‘lmagan tovarli buyurtmalar"):
        valid = order_data(prepared, sale, status="B#N")
        invalid = order_data(prepared, sale, number=reference + "X", status="B#N")
        missing = "BAD" + reference
        invalid["order_products"][0]["product_code"] = missing
        successes = external.expect_rejection(
            ORDER + "$import", {"order": [valid, invalid]}, reference=invalid["external_id"],
            reason=rf"(товар|продукт|ТМЦ|product|номенклатур).*{missing}", accepted=1,
        )
        require_fields(successes[0], external_id=reference)
        order_id = positive_id(successes[0]["deal_id"])
    with allure.step("5 · Faqat bitta buyurtma, 4 dona band va qarz yo‘q"):
        check_only_order(external, sale, order_id)
        check_reservation(external, prepared, sale, order_id, "B#N", 4)
    with allure.step("6 · Webda erkin qoldiq 6 dona"):
        verify_web_stock(open_web(), warehouse, product, 10, 6)


def run_repeat_status(smartup, open_web):
    _, external, _ = smartup
    prepared, sale = stocked_sale(smartup)
    order_id = reserve_four(external, prepared, sale)
    with allure.step("6 · «Новый» qayta yuborilganda ID va band miqdor saqlanadi"):
        check_only_order(external, sale, order_id)
        change_status(external, order_id, "B#N")
        check_only_order(external, sale, order_id)
        check_reservation(external, prepared, sale, order_id, "B#N", 4)
    with allure.step("7 · Webda ham to‘rt dona band"):
        _, _, product, warehouse = prepared
        verify_web_stock(open_web(), warehouse, product, 10, 6)
