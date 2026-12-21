"""Mijozlardan to'lovlar / Import"""
import allure
import pytest

from tests.api.core.endpoints.finance import cashin_import
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.sale import ledger, payment_box, payment_data


pytestmark = pytest.mark.api_external


def run_cashin_import(api, qa_order, smartup):
    """1. To‘lov summasi mijoz qarzini kamaytiradi."""
    with allure.step("1 · To‘lov summasi mijoz qarzini kamaytiradi"):
        prepared, sale, order = qa_order
        with payment_box(smartup[0], smartup[2]) as box:
            data = payment_data(sale, order, prepared[0] + "P", box, 10000)
            accepted(cashin_import(api, {"cashin": [data]}))
        ledger(api, sale["client"], 18000, 10000)


case = method_case(
    run_cashin_import, "Mijozlardan to'lovlar / Import",
    "POS-01 · To‘lov summasi mijoz qarzini kamaytiradi",
    "https://api.greenwhite.uz/#/documents-finance/payments-from-clients-import",
)


@case
def test_24_cashin_import(api, qa_order, smartup):
    run_cashin_import(api, qa_order, smartup)
