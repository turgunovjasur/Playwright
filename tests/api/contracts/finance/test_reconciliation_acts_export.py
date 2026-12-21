"""Solishtirma dalolatnoma / Eksport · https://api.greenwhite.uz/#/api-v2-sale/reconciliation-act-export"""
from decimal import Decimal

import allure

from tests.api.core.public_client import check, records
from tests.api.methods.finance import reconciliation_acts_export
from tests.api.business.sale import reconciliation_data
from ..checks import marks


pytestmark = marks("Solishtirma dalolatnoma / Eksport")


@allure.title("Solishtirma dalolatnoma / Eksport · To‘lovsiz sotuvdan so‘ng yakuniy qarz 28 000 so‘m")
def test_reconciliation_acts_export(api, qa_order):
    """1. To‘lovsiz sotuvdan so‘ng yakuniy qarz 28 000 so‘m."""
    with allure.step("1 · To‘lovsiz sotuvdan so‘ng yakuniy qarz 28 000 so‘m"):
        filters = reconciliation_data(qa_order[1]["client"])
        reply = reconciliation_acts_export(api, filters)
        check("Yakuniy qarz", Decimal(str(reply["ending_debit_amount"])), 28000)
        sales = [r for r in records(reply, "document_list", ("doc_type",)) if r["doc_type"] == "O"]
        check("Sotuvlar soni", len(sales), 1)
        check("Sotuv summasi", Decimal(str(sales[0]["debit_amount"])), 28000)
