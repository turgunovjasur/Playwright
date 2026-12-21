"""Xizmat / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.products import service_export
from tests.api.core.public_client import check, records
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_service_export(api, qa_code):
    """1. Begona xizmat kodi bilan barcha xizmatlar qaytib ketmaydi."""
    with allure.step("1 · Begona xizmat kodi bilan barcha xizmatlar qaytib ketmaydi"):
        reply = service_export(api, {"code": qa_code})
        check("Xizmatlar", records(reply, "service"), [])


case = method_case(
    run_service_export, "Xizmat / Eksport",
    "NEG-01 · Begona xizmat kodi bilan barcha xizmatlar qaytib ketmaydi",
    "https://api.greenwhite.uz/#/references/service-export",
)


@case
def test_93_service_export(api, qa_code):
    run_service_export(api, qa_code)
