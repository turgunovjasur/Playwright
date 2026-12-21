"""Ishlab chiqaruvchilar / Eksport · https://api.greenwhite.uz/#/references/producers-export"""
import allure

from tests.api.core.public_client import accepted, one_after_import
from tests.api.methods import products
from tests.api.methods.products import producer_export
from ..catalog import producer_data
from ..checks import marks


pytestmark = marks("Ishlab chiqaruvchilar / Eksport")


@allure.title("Ishlab chiqaruvchilar / Eksport · Ishlab chiqaruvchi aynan kontragent kodi bilan topiladi")
def test_producer_export(api, qa_producer):
    """1. Ishlab chiqaruvchi aynan kontragent kodi bilan topiladi."""
    with allure.step("1 · Ishlab chiqaruvchi aynan kontragent kodi bilan topiladi"):
        item = producer_data(qa_producer)
        accepted(products.producer_import(api, {"producer": [item]}), code=qa_producer)
        one_after_import(api, producer_export, "producer", {"person_code": qa_producer}, **item)
