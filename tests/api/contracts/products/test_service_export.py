"""Xizmat / Eksport · https://api.greenwhite.uz/#/references/service-export"""
import allure

from tests.api.core.public_client import check, records
from tests.api.methods.products import service_export
from ..checks import marks


pytestmark = marks("Xizmat / Eksport")


@allure.title("Xizmat / Eksport · Begona xizmat kodi bilan barcha xizmatlar qaytib ketmaydi")
def test_service_export(api, qa_code):
    """1. Begona xizmat kodi bilan barcha xizmatlar qaytib ketmaydi."""
    with allure.step("1 · Begona xizmat kodi bilan barcha xizmatlar qaytib ketmaydi"):
        reply = service_export(api, {"code": qa_code})
        check("Xizmatlar", records(reply, "service"), [])
