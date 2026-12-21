"""API-35 · Yuridik mijoz zonasini o‘zgartirganda manzil va buyurtma egasi"""
from decimal import Decimal
import re

import allure
import pytest

from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints import lists, partners
from tests.api.core.public_client import accepted, check, evidence
from tests.api.core.reporting import business_case
from tests.api.helpers.checks import selected_row
from tests.api.helpers.customer_rooms import client_data, read_client
from tests.api.helpers.payments import archived_order
from tests.api.helpers.receipts import prepare, receive_purchase
from tests.api.helpers.sale import prepare_sale, verify_order
from tests.api.helpers.warehouse_rooms import extra_room


pytestmark = pytest.mark.api_external


def check_client(api, data, coordinates, room_ids):
    row = read_client(api, data)
    identity = positive_id(row["person_id"])
    v2 = selected_row(api, lists.legal_person_list, "person_id", identity)
    require_fields(v2, address=data["address"], is_client="Y", name=data["name"])
    check("V2 zonalari", sorted(map(str, v2["room_ids"])), sorted(map(str, room_ids)))
    for card in (row, v2):
        check("Koordinata", list(map(Decimal, card["latlng"].split(","))), list(map(Decimal, coordinates.split(","))))
    evidence("Manzil", customer=identity, address=data["address"], rooms=room_ids, latlng=coordinates)
    return identity


def run_customer_rooms(smartup):
    """1–2. Ikki zona va yangi manzil. 3. Kirim. 4–5. Mijoz va filtr."""
    state, api, setup = smartup
    with allure.step("1 · Yuridik mijozga A va B, nazorat mijoziga B zonasini biriktirish"):
        prepared = prepare(smartup)
        ref = prepared[0]
        a = extra_room(state, state.admin())
        b = state.payload("room")["code"]
        customer = client_data("L" + ref, [a["code"], b])
        control = client_data("K" + ref, [b])
        for record in (customer, control):
            accepted(partners.legal_person_import(api, {"legal_person": [record]}), code=record["code"])
        point = customer["latlng"]
        identity = check_client(api, customer, point, [a["room_id"], state["room_id"]])
        other = check_client(api, control, point, [state["room_id"]])
    with allure.step("2 · Koordinatani yubormasdan manzilni yangilash va A zonasini olib tashlash"):
        revised = dict(customer, person_id=int(identity), address="QA 2", rooms=[{"room_code": b}])
        del revised["latlng"]
        accepted(partners.legal_person_import(api, {"legal_person": [revised]}), code=customer["code"])
        check("Mijoz ID", check_client(api, revised, point, [state["room_id"]]), identity)
        check("Nazorat mijoz ID", check_client(api, control, point, [state["room_id"]]), other)
    sale = prepare_sale(smartup, prepared, customer=(customer["code"], identity))
    receive_purchase(smartup, prepared, (10,))
    with allure.step("4 · Buyurtmadagi mijoz, egasi va ish zonasi"):
        order = archived_order(api, prepared, sale, ref, 1)
        row = verify_order(api, prepared, sale, order, "A", units=1)
        evidence("Manzilli sotuv", order=order, room=row.get("room_code"), owner=row.get("owner_person_code"))
        require_fields(row, room_code=b, owner_person_code=customer["code"])
    with allure.step("5 · Noma’lum ish zonasi uchun butun ro‘yxat qaytmaydi"):
        bad = {"rooms": [{"room_code": "X" + ref}]}
        result = partners.legal_person_export(api, bad, expected_status=400)
        check("Noto‘g‘ri zona sababi", bool(re.search(r"room|зон|зона|hudud", result["message"], re.I)), True)
        check("Rad etilgan so‘rov", result.get("legal_person", []), [])


case = business_case(
    run_customer_rooms, "API-35 · Yuridik mijoz zonasini o‘zgartirganda manzil va buyurtma egasi",
)


@case
def test_35_change_customer_room(smartup):
    run_customer_rooms(smartup)
