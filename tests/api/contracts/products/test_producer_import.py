"""Ishlab chiqaruvchilar / Import · https://api.greenwhite.uz/#/references/producers-import"""
import allure

from tests.api.core.public_client import accepted
from tests.api.methods.products import producer_import
from ..catalog import producer_data
from ..checks import marks


pytestmark = marks("Ishlab chiqaruvchilar / Import")


@allure.title("Ishlab chiqaruvchilar / Import · Alohida yuridik shaxs ishlab chiqaruvchi sifatida saqlanadi")
def test_producer_import(api, qa_producer):
    """1. Alohida yuridik shaxs ishlab chiqaruvchi sifatida saqlanadi."""
    with allure.step("1 · Alohida yuridik shaxs ishlab chiqaruvchi sifatida saqlanadi"):
        reply = producer_import(api, {"producer": [producer_data(qa_producer)]})
        accepted(reply, code=qa_producer)
