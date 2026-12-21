"""Tashkilotlararo ko'chirish statusini o'zgartirish"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import branch_movement_change_status
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.branch_transfer import submit_draft, verify_transfer


pytestmark = pytest.mark.api_external


def run_branch_movement_change_status(api, qa_transfer):
    """1. Qoralama bekor qilinadi."""
    with allure.step("1 · Qoralama bekor qilinadi"):
        doc = qa_transfer
        identity = submit_draft(api, doc)
        accepted(branch_movement_change_status(api, {"movement": [{"movement_id": identity, "status": "L"}]}))
        verify_transfer(api, doc, "L", identity)


case = method_case(
    run_branch_movement_change_status, "Tashkilotlararo ko'chirish statusini o'zgartirish",
    "POS-01 · Qoralama bekor qilinadi",
    "https://api.greenwhite.uz/#/documents-warehouse/cross-organizational-movement-status-change",
)


@case
def test_107_branch_movement_change_status(api, qa_transfer):
    run_branch_movement_change_status(api, qa_transfer)
