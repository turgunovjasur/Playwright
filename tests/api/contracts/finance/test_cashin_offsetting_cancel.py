"""Mijozlardan to'lovlar / Zachyotni bekor qilish · https://api.greenwhite.uz/#/documents-finance/payments-from-clients-offsetting-cancel"""
import allure

from tests.api.core.public_client import accepted
from tests.api.methods.finance import cashin_offsetting_cancel
from ..checks import marks


pytestmark = marks("Mijozlardan to'lovlar / Zachyotni bekor qilish")


@allure.title("Mijozlardan to'lovlar / Zachyotni bekor qilish · To‘lov bog‘lanishini ikkinchi marta bekor qilib bo‘lmaydi")
def test_cashin_offsetting_cancel(api, qa_payment):
    """1. To‘lov bog‘lanishini ikkinchi marta bekor qilib bo‘lmaydi."""
    with allure.step("1 · To‘lov bog‘lanishini ikkinchi marta bekor qilib bo‘lmaydi"):
        identity, _, _ = qa_payment
        request = {"offsetting_cancel": [{"cashin_id": identity}]}
        accepted(cashin_offsetting_cancel(api, request), code=identity)
        api.expect_rejection(cashin_offsetting_cancel, request, reference=identity, reason=r"offset is not found|взаиморасч|зач[её]т")
