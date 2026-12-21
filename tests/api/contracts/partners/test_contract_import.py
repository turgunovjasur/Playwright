"""Shartnoma / Import · https://api.greenwhite.uz/#/references/contract-import"""
from uuid import uuid4

import allure

from tests.api.core.client import positive_id, require_fields
from tests.api.core.public_client import accepted, check, now, one
from tests.api.methods import partners
from tests.api.methods.partners import contract_import
from tests.api.business.order_contracts import contract_data, save_contract, verify_conflict
from ..checks import marks, today


pytestmark = marks("Shartnoma / Import")


@allure.title("Shartnoma / Import · Noma’lum kontragentga shartnoma ochilmaydi")
def test_contract_import(api, qa_code):
    """1. Noma’lum kontragentga shartnoma ochilmaydi."""
    with allure.step("1 · Noma’lum kontragentga shartnoma ochilmaydi"):
        item = {"code": qa_code, "external_id": qa_code, "contract_number": qa_code, "contract_date": today(),
                "person_code": qa_code, "currency_code": "860", "state": "A", "name": qa_code}
        reply = contract_import(api, {"contract": [item]}, expected_status=400)
        require_fields(reply, error_code="A02-24-008")
        check("Rad etilgan mijoz", qa_code in reply["message"], True)
        check("Saqlangan shartnomalar", reply.get("successes", []), [])


@allure.title("Shartnoma / Import · Yangi mijozga shartnoma yoziladi va kod bilan topiladi")
def test_contract_import_save(api, smartup, qa_code):
    """1. Yangi mijozga shartnoma yoziladi va kod bilan topiladi."""
    with allure.step("1 · Yangi mijozga shartnoma yoziladi va kod bilan topiladi"):
        state, _, setup = smartup
        client = "C" + qa_code
        state.send(setup, "natural_client", first_name=client, code=client)
        item = {"code": qa_code, "external_id": qa_code, "contract_number": qa_code, "contract_date": today(),
                "person_code": client, "currency_code": "860", "state": "A", "name": qa_code}
        accepted(contract_import(api, {"contract": [item]}), code=qa_code)
        reply = partners.contract_export(api, {"external_id": qa_code})
        row = one(reply, "contract", code=qa_code, contract_number=qa_code, person_code=client, currency_code="860")
        positive_id(row["contract_id"])


@allure.title("Shartnoma / Import · Ikki shartnomaning sonli ID lari aralashtirilsa amal rad etiladi")
def test_contract_import_numeric_conflict(smartup, qa_code):
    """1. Ikki sonli tashqi ID. 2. Zid ID lar. 3. Ikkala shartnoma o‘zgarmagan."""
    state, api, setup = smartup
    with allure.step("1 · Bitta mijozga sonlardan iborat ikki xil tashqi ID bilan shartnoma saqlash"):
        client = "C" + qa_code
        state.send(setup, "natural_client", first_name=client, code=client)
        start = now().date()
        first = contract_data(qa_code + "A", client, start, 30)
        second = contract_data(qa_code + "B", client, start, 60)
        for item in (first, second):
            item["external_id"] = str(uuid4().int % 10**17 + 10**17)
        ids = save_contract(api, first), save_contract(api, second)
        check("Shartnomalar alohida saqlandi", ids[0] != ids[1], True)
    with allure.step("2 · Zid ID larni rad etish va ikkala shartnomani qayta tekshirish"):
        verify_conflict(api, first, second, ids)
