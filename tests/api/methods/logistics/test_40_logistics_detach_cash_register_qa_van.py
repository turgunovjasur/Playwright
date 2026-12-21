"""Logistika: kassani ajratish"""
import allure
import pytest

from tests.api.core.endpoints import logistics
from tests.api.core.endpoints.logistics import logistics_detach_cash_register
from tests.api.core.public_client import accepted, check
from tests.api.core.reporting import method_case
from tests.api.helpers.fiscal import isolated_van


pytestmark = pytest.mark.api_external


def run_logistics_detach_cash_register_qa_van(api, smartup, qa_code):
    """1. Alohida QA furgoniga kassani ulab ajratish."""
    with allure.step("1 · Alohida QA furgoniga kassani ulab ajratish"):
        with isolated_van(smartup, qa_code) as (van, register, linked, attach, detach):
            accepted(logistics.logistics_attach_cash_register(api, attach), code=van)
            check("Ulangan kassa", linked(), register)
            accepted(logistics_detach_cash_register(api, detach), code=van)
            check("Kassa ajratildi", linked(), "")


case = method_case(
    run_logistics_detach_cash_register_qa_van, "Logistika: kassani ajratish",
    "POS-01 · Alohida QA furgoniga kassani ulab ajratish",
    "https://api.greenwhite.uz/#/documents-logistics/logistics-detach-cash-register",
)


@case
def test_40_logistics_detach_cash_register_qa_van(api, smartup, qa_code):
    run_logistics_detach_cash_register_qa_van(api, smartup, qa_code)
