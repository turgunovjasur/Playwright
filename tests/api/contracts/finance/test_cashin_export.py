"""Mijozlardan to'lovlar / Eksport · https://api.greenwhite.uz/#/documents-finance/payments-from-clients-export"""
import allure

from tests.api.core.public_client import one
from tests.api.methods.finance import cashin_export
from ..checks import marks


pytestmark = marks("Mijozlardan to'lovlar / Eksport")


@allure.title("Mijozlardan to'lovlar / Eksport · To‘lov kodi bo‘yicha mijoz va summa")
def test_cashin_export(api, qa_payment):
    """1. To‘lov kodi bo‘yicha mijoz va summa."""
    with allure.step("1 · To‘lov kodi bo‘yicha mijoz va summa"):
        identity, number, client = qa_payment
        one(cashin_export(api, {"external_id": number}), "cashin", cashin_id=identity, client_code=client,
            cashin_number=number, amount=10000, posted="Y")
