"""Markirovka kodi / Eksport"""
import allure
import pytest

from tests.api.core import pending
from tests.api.core.public_client import check
from tests.api.core.reporting import method_case
from tests.api.helpers.marked_goods import marking_rows


pytestmark = pytest.mark.api_external


def run_marking_code_export_unknown_order(api):
    """1. Mavjud bo‘lmagan ID ga count=0 va bo‘sh data qaytishi."""
    with allure.step("1 · Mavjud bo‘lmagan buyurtma uchun boshqa kodlar chiqmaydi"):
        check("Noma’lum buyurtma", marking_rows(api, -1), [])


case = method_case(
    run_marking_code_export_unknown_order, "Markirovka kodi / Eksport",
    "NEG-01 · Noma’lum buyurtmada kodlar ro‘yxati bo‘sh",
    "https://api.greenwhite.uz/#/documents-sale/marking-code-export",
    pending.marking_export,
)


@case
def test_45_marking_code_export_unknown_order(api):
    run_marking_code_export_unknown_order(api)
