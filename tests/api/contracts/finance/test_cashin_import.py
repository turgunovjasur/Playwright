"""Mijozlardan to'lovlar / Import · https://api.greenwhite.uz/#/documents-finance/payments-from-clients-import"""
import allure

from tests.api.core.public_client import accepted
from tests.api.methods.finance import cashin_import
from tests.api.business.sale import ledger, payment_box, payment_data
from ..checks import marks


pytestmark = marks("Mijozlardan to'lovlar / Import")


@allure.title("Mijozlardan to'lovlar / Import · To‘lov summasi mijoz qarzini kamaytiradi")
def test_cashin_import(api, qa_order, smartup):
    """1. To‘lov summasi mijoz qarzini kamaytiradi."""
    with allure.step("1 · To‘lov summasi mijoz qarzini kamaytiradi"):
        prepared, sale, order = qa_order
        with payment_box(smartup[0], smartup[2]) as box:
            data = payment_data(sale, order, prepared[0] + "P", box, 10000)
            accepted(cashin_import(api, {"cashin": [data]}))
        ledger(api, sale["client"], 18000, 10000)
