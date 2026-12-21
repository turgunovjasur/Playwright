"""Markirovkani dezagregatsiya qilish · https://api.greenwhite.uz/#/documents-warehouse/marking-disaggregation"""
import allure

from tests.api.core import pending
from tests.api.core.public_client import accepted
from tests.api.methods.warehouse import marking_disaggregation
from tests.api.business.warehouse_rooms import ensure_warehouses
from ..checks import marks
from ..marked_goods import aggregate_lot, claim_code


pytestmark = marks("Markirovkani dezagregatsiya qilish")


@pending.marking_disaggregation
@allure.title("Markirovkani dezagregatsiya qilish · Noma’lum markirovkani ajratish rad etiladi")
def test_marking_disaggregation(api, qa_code, smartup):
    """1. Noma’lum markirovkani ajratish rad etiladi."""
    with allure.step("1 · Noma’lum markirovkani ajratish rad etiladi"):
        source = ensure_warehouses(smartup)[0]
        item = {"warehouse_code": source["code"], "external_id": qa_code, "marking_codes": [qa_code]}
        api.expect_rejection(marking_disaggregation, {"disaggregation": [item]},
                             reason=r"коды? маркировки не найден|marking codes? (?:were |are )?not found|Raise_109",
                             reference=qa_code)


@allure.title("Markirovka · Ichki kodlari bor QA qutisini faqat bir marta ajratish")
def test_marking_disaggregation_new_lot(api, smartup, qa_code):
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
