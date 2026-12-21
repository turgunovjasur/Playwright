"""Markirovka kodi / Eksport · https://api.greenwhite.uz/#/documents-sale/marking-code-export"""
import allure

from tests.api.core import pending
from tests.api.core.public_client import check
from ..checks import marks
from ..marked_goods import marking_rows


pytestmark = marks("Markirovka kodi / Eksport")


@pending.marking_export
@allure.title("Markirovka kodi / Eksport · Markirovkasiz tovar kodlar ro‘yxatini bo‘sh qaytaradi")
def test_marking_code_export(api, qa_order):
    """1. Markirovkasiz tovar kodlar ro‘yxatini bo‘sh qaytaradi."""
    with allure.step("1 · Markirovkasiz tovar kodlar ro‘yxatini bo‘sh qaytaradi"):
        check("Markirovkasiz buyurtma", marking_rows(api, qa_order[2]), [])


@pending.marking_export
@allure.title("Markirovka kodi / Eksport · Noma’lum buyurtmada kodlar ro‘yxati bo‘sh")
def test_marking_code_export_unknown_order(api):
    """1. Mavjud bo‘lmagan ID ga count=0 va bo‘sh data qaytishi."""
    with allure.step("1 · Mavjud bo‘lmagan buyurtma uchun boshqa kodlar chiqmaydi"):
        check("Noma’lum buyurtma", marking_rows(api, -1), [])
