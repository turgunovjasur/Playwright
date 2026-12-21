"""API-19 · Omborni ikkita zonadan faqat bittasiga o‘tkazish"""
from uuid import uuid4

import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints import warehouse as wh
from tests.api.core.public_client import check, evidence
from tests.api.core.reporting import business_case
from tests.api.helpers.warehouse_rooms import (
    coded_warehouses, ensure_warehouses, extra_room, read_warehouse, save_warehouse, warehouse_data,
)


pytestmark = pytest.mark.api_external


def room_link(setup, room, identity, attached):
    data = {"room_id": room, "attached": "Y" if attached else "N"}
    row = setup.one("anor/mrf/room_attachment:table_warehouse", ["warehouse_id", "name"],
                  filters=["warehouse_id", "=", identity], data=data)
    require_fields(row, warehouse_id=identity)


def run_warehouse_rooms(smartup):
    """1. Zona va tur. 2. Ikkala zona. 3. Bitta zona. 4. ID ustuvorligi."""
    state, external, setup = smartup
    with allure.step("1 · Asosiy omborga tegmasdan qo‘shimcha zona va tur tayyorlash"):
        first = state.payload("room")
        admin = state.admin()
        second = extra_room(state, admin)
        other = ensure_warehouses(smartup)[0]
        code = str(uuid4().int)[:15]
        data = warehouse_data(state, setup, code, "QA19-" + code, [first, second])
        evidence("Ombor uchun kod", code=code, kind=data["warehouse_type_code"])
        check("Yangi QA ombori", external.rows(wh.warehouse_export, "warehouse", {"code": code}), [])
    with allure.step("2 · Bitta yangi omborni ikkita zonaga biriktirish"):
        save_warehouse(external, data)
        identity = read_warehouse(external, data, code=code)
        check("Asosiy ombor saqlandi", identity != str(state["warehouse_id"]), True)
        room_link(setup, state["room_id"], identity, True)
        room_link(admin, second["room_id"], identity, True)
        evidence("Ikki zona", warehouse=identity, code=code, rooms=[state["room_id"], second["room_id"]])
    with allure.step("3 · Xuddi shu ID bilan faqat ikkinchi zonani qoldirish"):
        data.update(warehouse_id=identity, rooms=[{"room_code": second["code"]}])
        save_warehouse(external, data)
        check("ID o‘zgarmadi", read_warehouse(external, data, code=code), identity)
        room_link(setup, state["room_id"], identity, False)
        room_link(admin, second["room_id"], identity, True)
        ids = [str(r["warehouse_id"]) for r in coded_warehouses(state, setup)]
        check("Birinchi zonadan chiqarildi", identity in ids, False)
        check("Avvalgi ombor qoldi", str(other["warehouse_id"]) in ids, True)
    with allure.step("4 · Eksportga boshqa kod berilsa ham ID ustuvor"):
        found = read_warehouse(external, data, warehouse_id=identity, code=other["code"])
        check("Eksport ombori", found, identity)
        evidence("Eksport", warehouse=found, other=other["warehouse_id"], room=second["room_id"])


case = business_case(
    run_warehouse_rooms, "API-19 · Omborni ikkita zonadan faqat bittasiga o‘tkazish",
)


@case
def test_19_change_warehouse_rooms(smartup):
    run_warehouse_rooms(smartup)
