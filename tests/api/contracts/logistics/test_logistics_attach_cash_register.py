"""Logistika: kassani biriktirish · https://api.greenwhite.uz/#/documents-logistics/logistics-attach-cash-register"""
from uuid import UUID

import allure

from tests.api.core.public_client import accepted, check
from tests.api.methods.logistics import logistics_attach_cash_register
from ..checks import marks
from ..fiscal import isolated_van, new_van


pytestmark = marks("Logistika: kassani biriktirish")


@allure.title("Logistika: kassani biriktirish · Mavjud bo‘lmagan transport ID si rad etiladi")
def test_logistics_attach_cash_register(api, qa_code):
    """1. Mavjud bo‘lmagan transport ID si rad etiladi."""
    with allure.step("1 · Mavjud bo‘lmagan transport ID si rad etiladi"):
        item = {"van_id": -1, "cash_register_id": qa_code, "cash_register_kind": "A"}
        api.expect_rejection(logistics_attach_cash_register, {"data": [item]},
                             reason=r"van|транспорт|машин|no_data_found|не найден|not found", reference="-1")


@allure.title("Arca · Mavjud furgonga noma’lum kuryer kassasi ulanmaydi")
def test_logistics_attach_cash_register_unknown_courier(api, smartup, qa_code):
    """1. Bo‘sh furgon. 2. Noma’lum kuryer. 3. Bog‘lanish saqlanmaganini tasdiqlash."""
    with allure.step("1 · Faqat shu test uchun bo‘sh furgon ochish"):
        van, linked = new_van(smartup[2], qa_code)
    with allure.step("2 · Arca ro‘yxatida yo‘q kassa uchun izohli rad javobi"):
        item = {"van_id": van, "cash_register_kind": "A", "cash_register_id": str(UUID(int=0))}
        api.expect_rejection(logistics_attach_cash_register, {"data": [item]}, reference=van,
                             reason=r"аппарат фискализации не найден|cash register.*not found|fiscal.*not found")
    with allure.step("3 · Furgon kartasida kassa hali bo‘sh"):
        check("Kassa bog‘lanmagan", linked(), "")


@allure.title("Logistika: kassani biriktirish · Alohida QA furgoniga kassani ulash")
def test_logistics_attach_cash_register_qa_van(api, smartup, qa_code):
    """1. Alohida QA furgoniga kassani ulash."""
    with allure.step("1 · Alohida QA furgoniga kassani ulash"):
        with isolated_van(smartup, qa_code) as (van, register, linked, attach, detach):
            accepted(logistics_attach_cash_register(api, attach), code=van)
            check("Ulangan kassa", linked(), register)
