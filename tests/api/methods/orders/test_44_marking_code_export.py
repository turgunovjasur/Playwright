"""Markirovka kodi / Eksport"""
import allure
import pytest

from tests.api.core import pending
from tests.api.core.public_client import check
from tests.api.core.reporting import method_case
from tests.api.helpers.marked_goods import marking_rows


pytestmark = pytest.mark.api_external


def run_marking_code_export(api, qa_order):
    """1. Markirovkasiz tovar kodlar ro‘yxatini bo‘sh qaytaradi."""
    with allure.step("1 · Markirovkasiz tovar kodlar ro‘yxatini bo‘sh qaytaradi"):
        check("Markirovkasiz buyurtma", marking_rows(api, qa_order[2]), [])


case = method_case(
    run_marking_code_export, "Markirovka kodi / Eksport",
    "POS-01 · Markirovkasiz tovar kodlar ro‘yxatini bo‘sh qaytaradi",
    "https://api.greenwhite.uz/#/documents-sale/marking-code-export",
    pending.marking_export,
)


@case
def test_44_marking_code_export(api, qa_order):
    run_marking_code_export(api, qa_order)
