"""Tashkilotlararo ko'chirish / Eksport · https://api.greenwhite.uz/#/documents-warehouse/cross-organizational-movement-export"""
import allure

from tests.api.business.branch_transfer import change_status, submit_draft
from tests.api.core.public_client import one
from tests.api.methods.warehouse import branch_movement_export
from ..checks import marks


pytestmark = marks("Tashkilotlararo ko'chirish / Eksport")


@allure.title("Tashkilotlararo ko'chirish / Eksport · Ikki filial va hujjat ID si mos")
def test_branch_movement_export(api, qa_transfer):
    """1. Ikki filial va hujjat ID si mos."""
    with allure.step("1 · Ikki filial va hujjat ID si mos"):
        doc = qa_transfer
        identity = submit_draft(api, doc)
        reply = branch_movement_export(api, {"movement_id": identity})
        one(reply, "movement", movement_id=identity, from_filial_code=doc["from_filial_code"],
            to_filial_code=doc["to_filial_code"], external_id=doc["external_id"])
        change_status(api, doc, identity, "L")
