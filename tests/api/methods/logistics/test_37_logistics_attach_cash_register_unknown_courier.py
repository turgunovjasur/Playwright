"""Logistika: kassani biriktirish"""
from uuid import UUID

import allure
import pytest

from tests.api.core.endpoints.logistics import logistics_attach_cash_register
from tests.api.core.public_client import check
from tests.api.core.reporting import method_case
from tests.api.helpers.fiscal import new_van


pytestmark = pytest.mark.api_external


def run_logistics_attach_cash_register_unknown_courier(api, smartup, qa_code):
    """1. Bo‘sh furgon. 2. Noma’lum kuryer. 3. Bog‘lanish saqlanmaganini tasdiqlash."""
    with allure.step("1 · Faqat shu test uchun bo‘sh furgon ochish"):
        van, linked = new_van(smartup[2], qa_code)
    with allure.step("2 · Arca ro‘yxatida yo‘q kassa uchun izohli rad javobi"):
        item = {"van_id": van, "cash_register_kind": "A", "cash_register_id": str(UUID(int=0))}
        api.expect_rejection(logistics_attach_cash_register, {"data": [item]}, reference=van,
                             reason=r"аппарат фискализации не найден|cash register.*not found|fiscal.*not found")
    with allure.step("3 · Furgon kartasida kassa hali bo‘sh"):
        check("Kassa bog‘lanmagan", linked(), "")


case = method_case(
    run_logistics_attach_cash_register_unknown_courier, "Logistika: kassani biriktirish",
    "NEG-02 · Mavjud furgonga noma’lum kuryer kassasi ulanmaydi",
    "https://api.greenwhite.uz/#/documents-logistics/logistics-attach-cash-register",
)


@case
def test_37_logistics_attach_cash_register_unknown_courier(api, smartup, qa_code):
    run_logistics_attach_cash_register_unknown_courier(api, smartup, qa_code)
