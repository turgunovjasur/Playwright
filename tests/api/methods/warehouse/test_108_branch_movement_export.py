"""Tashkilotlararo ko'chirish / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import branch_movement_export
from tests.api.core.public_client import one
from tests.api.core.reporting import method_case
from tests.api.helpers.branch_transfer import change_status, submit_draft


pytestmark = pytest.mark.api_external


def run_branch_movement_export(api, qa_transfer):
    """1. Ikki filial va hujjat ID si mos."""
    with allure.step("1 · Ikki filial va hujjat ID si mos"):
        doc = qa_transfer
        identity = submit_draft(api, doc)
        reply = branch_movement_export(api, {"movement_id": identity})
        one(reply, "movement", movement_id=identity, from_filial_code=doc["from_filial_code"],
            to_filial_code=doc["to_filial_code"], external_id=doc["external_id"])
        change_status(api, doc, identity, "L")


case = method_case(
    run_branch_movement_export, "Tashkilotlararo ko'chirish / Eksport",
    "POS-01 · Ikki filial va hujjat ID si mos",
    "https://api.greenwhite.uz/#/documents-warehouse/cross-organizational-movement-export",
)


@case
def test_108_branch_movement_export(api, qa_transfer):
    run_branch_movement_export(api, qa_transfer)
