"""Tashkilotlararo ko'chirish / Import · https://api.greenwhite.uz/#/documents-warehouse/cross-organizational-movement-import"""
import allure

from ...branch_transfer import change_status, verify_transfer
from ...client import accepted
from ...methods.warehouse import branch_movement_import
from ..checks import marks


pytestmark = marks("Tashkilotlararo ko'chirish / Import")


@allure.title("Tashkilotlararo ko'chirish / Import · Qoralamani boshqa filialga yaratish")
def test_branch_movement_import(api, qa_transfer):
    """1. Qoralamani boshqa filialga yaratish."""
    with allure.step("1 · Qoralamani boshqa filialga yaratish"):
        doc = qa_transfer
        accepted(branch_movement_import(api, {"movement": [doc]}))
        identity = verify_transfer(api, doc, "D")
        change_status(api, doc, identity, "L")
