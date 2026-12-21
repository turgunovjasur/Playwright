"""Mijozlardan to'lovlar / Zachyotni bekor qilish"""
import allure
import pytest

from tests.api.core.endpoints.finance import cashin_offsetting_cancel
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case


pytestmark = pytest.mark.api_external


def run_cashin_offsetting_cancel(api, qa_payment):
    """1. To‘lov bog‘lanishini ikkinchi marta bekor qilib bo‘lmaydi."""
    with allure.step("1 · To‘lov bog‘lanishini ikkinchi marta bekor qilib bo‘lmaydi"):
        identity, _, _ = qa_payment
        request = {"offsetting_cancel": [{"cashin_id": identity}]}
        accepted(cashin_offsetting_cancel(api, request), code=identity)
        api.expect_rejection(cashin_offsetting_cancel, request, reference=identity, reason=r"offset is not found|взаиморасч|зач[её]т")


case = method_case(
    run_cashin_offsetting_cancel, "Mijozlardan to'lovlar / Zachyotni bekor qilish",
    "NEG-01 · To‘lov bog‘lanishini ikkinchi marta bekor qilib bo‘lmaydi",
    "https://api.greenwhite.uz/#/documents-finance/payments-from-clients-offsetting-cancel",
)


@case
def test_25_cashin_offsetting_cancel(api, qa_payment):
    run_cashin_offsetting_cancel(api, qa_payment)
