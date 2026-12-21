"""Logistika: kassani ajratish · https://api.greenwhite.uz/#/documents-logistics/logistics-detach-cash-register"""
import allure

from tests.api.core.public_client import accepted, check
from tests.api.methods import logistics
from tests.api.methods.logistics import logistics_detach_cash_register
from ..checks import marks
from ..fiscal import isolated_van


pytestmark = marks("Logistika: kassani ajratish")


@allure.title("Logistika: kassani ajratish · Mavjud bo‘lmagan transport ID si rad etiladi")
def test_logistics_detach_cash_register(api):
    """1. Mavjud bo‘lmagan transport ID si rad etiladi."""
    with allure.step("1 · Mavjud bo‘lmagan transport ID si rad etiladi"):
        item = {"van_id": -1}
        api.expect_rejection(logistics_detach_cash_register, {"vans": [item]},
                             reason=r"van|транспорт|машин|no_data_found|не найден|not found", reference="-1")


@allure.title("Logistika: kassani ajratish · Alohida QA furgoniga kassani ulab ajratish")
def test_logistics_detach_cash_register_qa_van(api, smartup, qa_code):
    """1. Alohida QA furgoniga kassani ulab ajratish."""
    with allure.step("1 · Alohida QA furgoniga kassani ulab ajratish"):
        with isolated_van(smartup, qa_code) as (van, register, linked, attach, detach):
            accepted(logistics.logistics_attach_cash_register(api, attach), code=van)
            check("Ulangan kassa", linked(), register)
            accepted(logistics_detach_cash_register(api, detach), code=van)
            check("Kassa ajratildi", linked(), "")
