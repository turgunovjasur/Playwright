"""Dedicated UZS account for Smartup QA bank statements, separate from customer accounts."""

from tests.api.core.client import APIError, positive_id, require_fields


BANK_CODE = "00001"


def currency_id(api, code):
    row = api.one("anor/mr/filial+add:currencies", ["currency_id", "code", "name"],
                  filters=["code", "=", code])
    require_fields(row, code=code)
    return positive_id(row["currency_id"])


def _account_number(key):
    return "20208000" + positive_id(key).zfill(12)


def qa_account_details(code):
    return f"QA API18 {code}", _account_number(code)


def new_qa_account(api, code):
    """Include the account in the first save. Never rewrite a pre-existing person's card."""
    bank = api.one("anor/mr/person/legal_person+add:banks", ["bank_id", "bank_code", "name"],
                   data={"bank_code": BANK_CODE}, filters=["bank_code", "=", BANK_CODE])
    require_fields(bank, bank_code=BANK_CODE)
    name, number = qa_account_details(code)
    return {
        "bank_id": positive_id(bank["bank_id"]), "bank_code": BANK_CODE,
        "bank_account_name": name, "bank_account_code": number,
        "is_main": "N", "currency_id": currency_id(api, "860"), "state": "A",
    }


def verified_uzs_account(accounts, *, name, number, uzs_id):
    """Return the ID and bank name of one active QA account on the owner's card."""
    # Smartup returns positional rows: bank ID, name, MFO, account ID, number,
    # account name, main flag, currency ID, currency name, state, note.
    matches = [r for r in accounts if r[4] == number or r[5] == name]
    if len(matches) != 1:
        raise APIError(f"Bitta QA bank hisobi kerak, topildi: {len(matches)}")
    row = matches[0]
    if (str(row[2]), row[4], row[5], str(row[7]), row[9]) != (BANK_CODE, number, name, str(uzs_id), "A"):
        raise APIError("QA bank hisobining MFO, raqam, nom, valyuta yoki faol holati mos emas")
    return positive_id(row[3]), row[1]


def read_qa_account(api, person_id, code, uzs_id, *, legacy=False):
    """Older signed setups used the branch ID as the account suffix."""
    owner = api.model("anor/mr/person/legal_person+edit", person_id=person_id)
    require_fields(owner, person_id=person_id)
    number = _account_number(person_id if legacy else code)
    identity, _ = verified_uzs_account(
        owner["bank_accounts"], name=f"QA API18 {code}", number=number, uzs_id=uzs_id,
    )
    return identity, number
