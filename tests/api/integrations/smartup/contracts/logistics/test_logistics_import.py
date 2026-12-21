"""Logistika / Import · https://api.greenwhite.uz/#/documents-logistics/logistics-import"""
import allure

from ...client import accepted, one
from ...delivery import delivery_vehicle
from ...methods.logistics import logistics_import
from ...reservations import stocked_sale
from ...route_orders import read_route, verify_assignment
from ...sale import change_status, draft
from ..checks import marks, today


pytestmark = marks("Logistika / Import")


@allure.title("Logistika / Import · Noma’lum transportga buyurtma biriktirilmaydi")
def test_logistics_import(api, qa_code):
    """1. Noma’lum transportga buyurtma biriktirilmaydi."""
    with allure.step("1 · Noma’lum transportga buyurtma biriktirilmaydi"):
        item = {"external_id": qa_code, "delivery_date": today(), "expeditor_code": qa_code,
                "van_code": qa_code, "deals": [{"deal_id": -1}]}
        api.expect_rejection(logistics_import, {"logistics": [item]},
                             reason=r"транспорт|van|экспедитор|expeditor|deal|заказ|машин")


@allure.title("Logistika / Import · Yangi buyurtmani shu filialdagi ekspeditor marshrutiga bog‘lash")
def test_logistics_import_new_order(api, smartup, qa_code):
    """1. Yangi buyurtmani shu filialdagi ekspeditor marshrutiga bog‘lash."""
    with allure.step("1 · Yangi buyurtmani shu filialdagi ekspeditor marshrutiga bog‘lash"):
        state, _, setup = smartup
        vehicle = delivery_vehicle(state, setup)
        prepared, sale = stocked_sale(smartup)
        identity = draft(api, prepared, sale)
        change_status(api, identity, "B#N")
        doc = {"external_id": qa_code, "delivery_date": today(), "expeditor_code": sale["manager"],
               "van_code": vehicle, "deals": [{"deal_id": identity}]}
        accepted(logistics_import(api, {"logistics": [doc]}), code=qa_code)
        saved = read_route(api, doc)
        one(saved, "deals", deal_id=identity)
        verify_assignment(api, prepared, sale, identity, doc)
