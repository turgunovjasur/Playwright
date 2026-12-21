"""Tashkilotlararo ko'chirish / Import"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import branch_movement_import
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.branch_transfer import change_status, verify_transfer


pytestmark = pytest.mark.api_external


def run_branch_movement_import(api, qa_transfer):
    """1. Qoralamani boshqa filialga yaratish."""
    with allure.step("1 · Qoralamani boshqa filialga yaratish"):
        doc = qa_transfer
        accepted(branch_movement_import(api, {"movement": [doc]}))
        identity = verify_transfer(api, doc, "D")
        change_status(api, doc, identity, "L")


case = method_case(
    run_branch_movement_import, "Tashkilotlararo ko'chirish / Import",
    "POS-01 · Qoralamani boshqa filialga yaratish",
    "https://api.greenwhite.uz/#/documents-warehouse/cross-organizational-movement-import",
)


@case
def test_109_branch_movement_import(api, qa_transfer):
    run_branch_movement_import(api, qa_transfer)
