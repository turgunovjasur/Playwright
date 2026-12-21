"""Solishtirma dalolatnoma / Eksport"""
from decimal import Decimal

import allure
import pytest

from tests.api.core.endpoints.finance import reconciliation_acts_export
from tests.api.core.public_client import check, records
from tests.api.core.reporting import method_case
from tests.api.helpers.sale import reconciliation_data


pytestmark = pytest.mark.api_external


def run_reconciliation_acts_export(api, qa_order):
    """1. To‘lovsiz sotuvdan so‘ng yakuniy qarz 28 000 so‘m."""
    with allure.step("1 · To‘lovsiz sotuvdan so‘ng yakuniy qarz 28 000 so‘m"):
        filters = reconciliation_data(qa_order[1]["client"])
        reply = reconciliation_acts_export(api, filters)
        check("Yakuniy qarz", Decimal(str(reply["ending_debit_amount"])), 28000)
        sales = [r for r in records(reply, "document_list", ("doc_type",)) if r["doc_type"] == "O"]
        check("Sotuvlar soni", len(sales), 1)
        check("Sotuv summasi", Decimal(str(sales[0]["debit_amount"])), 28000)


case = method_case(
    run_reconciliation_acts_export, "Solishtirma dalolatnoma / Eksport",
    "POS-01 · To‘lovsiz sotuvdan so‘ng yakuniy qarz 28 000 so‘m",
    "https://api.greenwhite.uz/#/api-v2-sale/reconciliation-act-export",
)


@case
def test_26_reconciliation_acts_export(api, qa_order):
    run_reconciliation_acts_export(api, qa_order)
