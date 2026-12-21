"""Markirovkani dezagregatsiya qilish"""
import allure
import pytest

from tests.api.core.endpoints.warehouse import marking_disaggregation
from tests.api.core.public_client import accepted
from tests.api.core.reporting import method_case
from tests.api.helpers.marked_goods import aggregate_lot, claim_code


pytestmark = pytest.mark.api_external


def run_marking_disaggregation_new_lot(api, smartup, qa_code):
    """1. QA agregati. 2. Bir marta ajratish. 3. Boshqa hujjat bilan takrorlashni rad qilish."""
    with allure.step("1 · Ichki kodlari bor sinov qutisi va omborini tekshirish"):
        warehouse, parent = aggregate_lot(smartup)
    with allure.step("2 · Faqat shu QA agregatini ajratish"):
        item = {"warehouse_code": warehouse, "external_id": qa_code, "marking_codes": [parent]}
        claim_code(smartup[0], parent)
        accepted(marking_disaggregation(api, {"disaggregation": [item]}), code=qa_code)
    with allure.step("3 · Yangi external_id bilan ham o‘sha agregat ikkinchi marta ajratilmaydi"):
        retry = dict(item, external_id=qa_code + "R")
        api.expect_rejection(marking_disaggregation, {"disaggregation": [retry]}, reference=retry["external_id"],
                             reason=r"маркиров|агрег|разукруп|marking|aggregat|already used|использован")


case = method_case(
    run_marking_disaggregation_new_lot, "Markirovkani dezagregatsiya qilish",
    "POS-01 · Ichki kodlari bor QA qutisini faqat bir marta ajratish",
    "https://api.greenwhite.uz/#/documents-warehouse/marking-disaggregation",
)


@case
def test_117_marking_disaggregation_new_lot(api, smartup, qa_code):
    run_marking_disaggregation_new_lot(api, smartup, qa_code)
