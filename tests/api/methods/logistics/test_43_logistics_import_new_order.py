"""Logistika / Import"""
import allure
import pytest

from tests.api.helpers.reservations import prepare_new_order
from tests.api.core.endpoints.logistics import logistics_import
from tests.api.core.public_client import accepted, one
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import today
from tests.api.helpers.delivery import delivery_vehicle
from tests.api.helpers.route_orders import read_route, verify_assignment


pytestmark = pytest.mark.api_external


def run_logistics_import_new_order(api, smartup, qa_code):
    """1. Yangi buyurtmani shu filialdagi ekspeditor marshrutiga bog‘lash."""
    with allure.step("1 · Yangi buyurtmani shu filialdagi ekspeditor marshrutiga bog‘lash"):
        state, _, setup = smartup
        vehicle = delivery_vehicle(state, setup)
        prepared, sale, identity = prepare_new_order(api, smartup)
        doc = {"external_id": qa_code, "delivery_date": today(), "expeditor_code": sale["manager"],
               "van_code": vehicle, "deals": [{"deal_id": identity}]}
        accepted(logistics_import(api, {"logistics": [doc]}), code=qa_code)
        saved = read_route(api, doc)
        one(saved, "deals", deal_id=identity)
        verify_assignment(api, prepared, sale, identity, doc)


case = method_case(
    run_logistics_import_new_order, "Logistika / Import",
    "POS-01 · Yangi buyurtmani shu filialdagi ekspeditor marshrutiga bog‘lash",
    "https://api.greenwhite.uz/#/documents-logistics/logistics-import",
)


@case
def test_43_logistics_import_new_order(api, smartup, qa_code):
    run_logistics_import_new_order(api, smartup, qa_code)
