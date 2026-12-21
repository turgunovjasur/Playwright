"""Delivery attachment must preserve the order, reservation and omitted fields."""
import allure

from tests.api.core.client import positive_id, require_fields

from tests.api.methods import orders
from tests.api.core.public_client import check, evidence, import_one
from .inventory import stock
from .reservations import check_only_order, stocked_sale
from .sale import order_data, verify_order


def delivery_vehicle(state, setup):
    code = "QA" + state.code
    table = "anor/mrf/van_list:table"
    cols = ["van_id", "code", "van_number", "name", "state"]
    filters = ["code", "=", code]
    if not setup.table(table, cols, filters=filters):
        setup.call("anor/mrf/van+add:save", {
            "code": code, "van_number": code, "name": code, "carrying": "1000",
            "state": "A", "van_kind": "C", "user_ids": [],
        })
    van = setup.one(table, cols, filters=filters)
    require_fields(van, code=code, van_number=code, name=code, state="A")
    evidence("QA transporti", van=positive_id(van["van_id"]), number=code)
    return code


def attach(external, identity, **changes):
    result = orders.order_attach_data(external, {"order": [{"deal_id": identity, **changes}]})
    check("Yangilangan ID", [str(row["code"]) for row in result["successes"]], [identity])


def verify_delivery(smartup, prepared, sale, identity, note, van, pickup, *, updated=False):
    _, external, _ = smartup
    reference, _, goods, warehouse = prepared

    def ready(doc):
        return (doc["note"] or "", doc["van_code"] or "", doc["self_shipment"]) == (note, van, pickup)

    row = verify_order(external, prepared, sale, identity, "B#N", ready=ready if updated else None)
    check("Izoh", row["note"] or "", note)
    check("Transport", row["van_code"] or "", van)
    check("Olib ketish", row["self_shipment"], pickup)
    check("4 dona band", stock(external, warehouse, goods), (10, 6))
    evidence("Yetkazish", order=identity, number=reference, van=van, note=note, pickup=pickup, booked=4)


def run_delivery(smartup):
    state, external, setup = smartup
    with allure.step("QA filialida alohida transport tanlash"):
        van = delivery_vehicle(state, setup)
    prepared, sale = stocked_sale(smartup)
    reference, _, product, warehouse = prepared
    note = "QA " + reference
    with allure.step("4 · Transport bilan yangi buyurtma va 4 dona band"):
        data = order_data(prepared, sale, status="B#N")
        data.update(van_code=van, self_shipment="N")
        identity = positive_id(import_one(external, orders.order_import, "order", data)["deal_id"])
        verify_delivery(smartup, prepared, sale, identity, "", van, "N")
    with allure.step("5 · Faqat izoh yuborilganda TTN va transport saqlanadi"):
        attach(external, identity, note=note)
        verify_delivery(smartup, prepared, sale, identity, note, van, "N", updated=True)
    with allure.step("6 · Noma’lum transport rad etiladi va buyurtma o‘zgarmaydi"):
        missing = "BAD" + reference
        external.expect_rejection(orders.order_attach_data, {"order": [{"deal_id": identity, "van_code": missing}]},
                                  reference=identity, reason=r"транспорт|автомоб|машин|vehicle|van")
        verify_delivery(smartup, prepared, sale, identity, note, van, "N")
    with allure.step("7 · Mijoz o‘zi olib ketsa transport tozalanadi"):
        attach(external, identity, self_shipment="Y")
        verify_delivery(smartup, prepared, sale, identity, note, "", "Y", updated=True)
        check_only_order(external, sale, identity)
