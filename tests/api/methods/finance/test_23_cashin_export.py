"""Mijozlardan to'lovlar / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.finance import cashin_export
from tests.api.core.public_client import one
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_cashin_export(api, qa_payment):
    """1. To‘lov kodi bo‘yicha mijoz va summa."""
    with allure.step("1 · To‘lov kodi bo‘yicha mijoz va summa"):
        identity, number, client = qa_payment
        one(cashin_export(api, {"external_id": number}), "cashin", cashin_id=identity, client_code=client,
            cashin_number=number, amount=10000, posted="Y")


case = method_case(
    run_cashin_export, "Mijozlardan to'lovlar / Eksport",
    "POS-01 · To‘lov kodi bo‘yicha mijoz va summa",
    "https://api.greenwhite.uz/#/documents-finance/payments-from-clients-export",
)


@case
def test_23_cashin_export(api, qa_payment):
    run_cashin_export(api, qa_payment)
