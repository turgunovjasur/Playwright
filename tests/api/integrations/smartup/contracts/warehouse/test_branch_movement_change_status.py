"""Tashkilotlararo ko'chirish statusini o'zgartirish · https://api.greenwhite.uz/#/documents-warehouse/cross-organizational-movement-status-change"""
import allure

from ...branch_transfer import submit_draft, verify_transfer
from ...client import accepted
from ...methods.warehouse import branch_movement_change_status
from ..checks import marks


pytestmark = marks("Tashkilotlararo ko'chirish statusini o'zgartirish")


@allure.title("Tashkilotlararo ko'chirish statusini o'zgartirish · Qoralama bekor qilinadi")
def test_branch_movement_change_status(api, qa_transfer):
    """1. Qoralama bekor qilinadi."""
    with allure.step("1 · Qoralama bekor qilinadi"):
        doc = qa_transfer
        identity = submit_draft(api, doc)
        accepted(branch_movement_change_status(api, {"movement": [{"movement_id": identity, "status": "L"}]}))
        verify_transfer(api, doc, "L", identity)
