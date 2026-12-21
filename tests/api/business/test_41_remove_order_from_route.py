"""API-41 · Marshrutdan bir buyurtmani chiqarish va ikkala summani tekshirish"""
import allure
import pytest

from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints import logistics, orders
from tests.api.core.public_client import accepted, check, evidence, import_one
from tests.api.core.reporting import business_case
from tests.api.helpers.checks import today
from tests.api.helpers.delivery import delivery_vehicle
from tests.api.helpers.reservations import stocked_sale
from tests.api.helpers.route_orders import read_route, route_members, verify_assignment
from tests.api.helpers.sale import change_status, order_data, verify_order


pytestmark = pytest.mark.api_external


def route_order(api, prepared, sale, number, units):
    data = order_data(prepared, sale, number=number, units=units)
    identity = positive_id(import_one(api, orders.order_import, "order", data)["deal_id"])
    change_status(api, identity, "B#N")
    verify_order(api, prepared, sale, identity, "B#N", number=number, units=units)
    return identity


def save_route(api, doc, ids):
    data = dict(doc, deals=[{"deal_id": int(i)} for i in ids])
    accepted(logistics.logistics_import(api, {"logistics": [data]}), code=doc["external_id"])
    row = read_route(api, data)
    route = positive_id(row["logistics_id"])
    evidence("Marshrut", route=route, orders=route_members(row))
    check("Buyurtmalar takrorlanmagan va tarkibi mos", route_members(row), sorted(ids))
    return route


def run_route_orders(smartup):
    """1–3. Kirim. 4–5. Ikki buyurtma. 6–7. Tarkib va summalar."""
    state, api, setup = smartup
    prepared, sale = stocked_sale(smartup)
    ref = prepared[0]
    with allure.step("4 · Bir kunga 7 000 va 14 000 so‘mlik ikkita buyurtma"):
        vehicle = delivery_vehicle(state, setup)
        first = route_order(api, prepared, sale, ref + "A", 1)
        second = route_order(api, prepared, sale, ref + "B", 2)
        check("Buyurtmalar alohida", first != second, True)
    with allure.step("5 · Ikkala buyurtmani bitta ekspeditor va furgonga bog‘lash"):
        doc = {"external_id": ref, "delivery_date": today(), "van_code": vehicle,
               "expeditor_code": sale["manager"]}
        route = save_route(api, doc, [first, second])

        for order, number, units in ((first, ref + "A", 1), (second, ref + "B", 2)):
            verify_assignment(api, prepared, sale, order, doc, number=number, units=units)
    with allure.step("6 · O‘sha marshrutda faqat ikkinchi buyurtmani qoldirish"):
        doc["logistics_id"] = int(route)
        check("Marshrut ID saqlandi", save_route(api, doc, [second]), route)
    with allure.step("7 · Ikkala buyurtma saqlandi, summalari o‘zgarmadi"):
        a = verify_order(api, prepared, sale, first, "B#N", number=ref + "A", units=1)
        b = verify_order(api, prepared, sale, second, "B#N", number=ref + "B", units=2)
        require_fields(b, van_code=vehicle, expeditor_code=sale["manager"])
        evidence("Marshrutdan keyin", first=first, second=second, first_amount=a["total_amount"],
                 second_amount=b["total_amount"], first_van=a.get("van_code"), route=route)


case = business_case(
    run_route_orders, "API-41 · Marshrutdan bir buyurtmani chiqarish va ikkala summani tekshirish",
)


@case
def test_41_remove_order_from_route(smartup):
    run_route_orders(smartup)
