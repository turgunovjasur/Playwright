"""Logistika / Import · https://api.greenwhite.uz/#/documents-logistics/logistics-import"""
import allure

from tests.api.client import require_fields
from ...client import accepted, one
from ...delivery import delivery_vehicle
from ...methods import logistics
from ...methods.logistics import logistics_import
from ...reservations import stocked_sale
from ...sale import change_status, draft, verify_order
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
        saved = one(logistics.logistics_export(api, {"external_id": qa_code}), "logistics",
                    external_id=qa_code, expeditor_code=sale["manager"], van_code=vehicle)
        one(saved, "deals", deal_id=identity)
        row = verify_order(api, prepared, sale, identity, "B#N")
        require_fields(row, van_code=vehicle, expeditor_code=sale["manager"])
