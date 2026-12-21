"""Compare the public finance import and export with the daily account turnover."""
from dataclasses import dataclass
from decimal import Decimal
from uuid import uuid4

import allure

from tests.api.client import APIError, positive_id, require_fields

from .methods import finance as finance_api
from .client import check, evidence, exported, import_one, now


def operation_reason(state, setup, account):
    """Use a separate, coded QA movement type. Do not edit the standard chart or transaction types."""
    code = "QA" + account + state.code
    route = "anor/mkcs/cashflow_reason"
    table = route + "_list:table"
    cols = ["cashflow_reason_id", "name", "code", "cashflow_kind", "state"]
    filters = ["code", "=", code]
    coa = setup.one("anor/mk/coa_list:table", ["coa_id", "code"], filters=["code", "=", account])
    if not setup.table(table, cols, filters=filters):
        setup.call(route + "+add:save", {
            "code": code, "name": code, "state": "A", "cashflow_kind": "B",
            "corr_coa_id": positive_id(coa["coa_id"]), "ref_type": [], "ref_id": [],
            "robot_id": [], "article_id": [],
        })
    reason = setup.one(table, cols, filters=filters)
    require_fields(reason, name=code, state="A", cashflow_kind="B")
    model = setup.model(route + "+edit", cashflow_reason_id=reason["cashflow_reason_id"])
    require_fields(model, corr_coa_id=coa["coa_id"], code=code)
    return code


def qa_cashbox(state, setup):
    code = "QA17" + state.code
    table = "anor/mrf/room_attachment:table_cashbox"
    cols = ["cashbox_id", "name", "code"]
    filters = ["code", "=", code]
    scope = {"room_id": state["room_id"], "attached": "Y"}
    if not setup.table(table, cols, filters=filters, data=scope):
        setup.call("anor/mkcs/cashbox+add:save", {
            "name": code, "code": code, "state": "A", "room_ids": [state["room_id"]],
            "currency_ids": [state["currency_id_uzb"]], "responsible_person_id": "",
        })
    box = setup.one(table, cols, filters=filters, data=scope)
    saved = setup.model("anor/mkcs/cashbox+edit", cashbox_id=box["cashbox_id"])
    require_fields(saved, code=code, name=code, state="A")
    check("QA kassa valyutasi", [str(row[0]) for row in saved["currencies"]], [str(state["currency_id_uzb"])])
    return positive_id(box["cashbox_id"]), code


def counterparty(state, setup, reference):
    code = "L" + reference
    person = state.send(setup, "legal_person", name=code, code=code, is_supplier="Y")
    identity = positive_id(person["person_id"])
    saved = setup.model("anor/mr/person/legal_person+edit", person_id=identity)
    require_fields(saved, code=code, state="A", person_id=identity)
    return code, identity


@dataclass(frozen=True)
class Journal:
    kind: str
    title: str
    account_id: str
    account_code: str
    reason: str
    coa: str
    currency_id: str
    person: tuple[str, str]

    @property
    def key(self):
        return self.kind + "_operation"

    @property
    def methods(self):
        if self.kind == "cash":
            return finance_api.cash_operation_import, finance_api.cash_operation_export
        return finance_api.bank_operation_import, finance_api.bank_operation_export

    @property
    def account(self):
        return "cashbox" if self.kind == "cash" else "bank_account"

    def snapshot(self, external):
        day = now().strftime("%d.%m.%Y")
        rows = external.rows(self.methods[1], self.key, {"begin_operation_date": day, "end_operation_date": day})
        result = {}
        for row in rows:
            if row[self.account + "_code"] != self.account_code or row["currency_code"] != "860" or row["posted"] != "Y":
                continue
            key = positive_id(row["operation_id"])
            if key in result:
                raise APIError(f"{self.title} · takrorlangan ID {key}")
            sign = {"I": 1, "E": -1}[row["cashflow_kind"]]
            result[key] = sign * Decimal(row["amount"])
        return result

    def document(self, ref, direction, amount):
        return {"external_id": ref, "operation_number": ref, "operation_date": now().strftime("%d.%m.%Y"),
                "cashflow_kind": direction, "amount": str(amount), "posted": "Y", "currency_code": "860",
                self.account + "_code": self.account_code, "cashflow_reason_code": self.reason,
                "corr_coa_code": self.coa, "corr_person_code": self.person[0], "corr_person_kind": "L",
                "note": ref}

    def save(self, external, data):
        result = import_one(external, self.methods[0], self.key, data)
        check("Importdagi kod", str(result["code"]), data["external_id"])
        return self.read(external, data)

    def read(self, external, data):
        doc = exported(external, self.methods[1], self.key, data["external_id"],
                       ready=lambda row: Decimal(row["amount"]) == Decimal(data["amount"]))
        for field in (self.account + "_code", "cashflow_kind", "currency_code", "posted",
                      "corr_coa_code", "cashflow_reason_code", "corr_person_code", "note"):
            check(field, doc[field], data[field])
        if self.kind == "bank":
            persons = [str(r["ref_id"]) for r in doc["ref_codes"] if str(r["ref_type"]) == "1010"]
            check("Bankdagi kontragent ID", persons, [self.person[1]])
            check("Bankdagi hujjat raqami", doc["operation_number"], data["operation_number"])
        check("Summa", Decimal(doc["amount"]), Decimal(data["amount"]))
        identity = positive_id(doc["operation_id"])
        number = doc["operation_number"]
        if not number:
            raise APIError("Saqlangan operatsiya raqami bo‘sh")
        if data.get("operation_id"):
            require_fields(doc, operation_id=data["operation_id"], operation_number=data["operation_number"])
        evidence(self.title, operation=identity, number=number, direction=doc["cashflow_kind"], amount=doc["amount"])
        return identity, number


def check_balance(journal, external, before, entries):
    expected = {key: amount for (key, _), amount in entries}
    check("Ikkita yangi ID", len(expected.keys() - before.keys()), 2)
    after = journal.snapshot(external)
    check("Oldingi va yangi operatsiyalar", after, before | expected)
    opening, closing = sum(before.values()), sum(after.values())
    change = sum(expected.values())
    check("Qoldiq farqi", closing - opening, change)
    evidence("O‘tkazilgan hujjatlar bo‘yicha balans", account=journal.account_id, opening=opening,
             closing=closing, change=change, new_operations=len(after) - len(before))


def check_movements(smartup, journal, ref, *, received, spent, corrected, invalid_amount):
    _, external, _ = smartup
    before = journal.snapshot(external)
    evidence(journal.title, id=journal.account_id, balance=sum(before.values()))
    with allure.step(f"2 · {received} kirim, {spent} chiqim, farq +{received - spent}"):
        income = journal.document(ref + "I", "I", received)
        expense = journal.document(ref + "E", "E", spent)
        first = journal.save(external, income)
        second = journal.save(external, expense)
        check_balance(journal, external, before, [(first, received), (second, -spent)])
    with allure.step(f"3 · Chiqimni {corrected} ga yangilash, farq +{received - corrected}"):
        expense.update(operation_id=second[0], operation_number=second[1], amount=str(corrected))
        check("Chiqim ID va raqami", journal.save(external, expense), second)
        entries = [(first, received), (second, -corrected)]
        check_balance(journal, external, before, entries)
    with allure.step(f"4 · {invalid_amount} so‘m rad etiladi, ikkala hujjat va qoldiq saqlanadi"):
        invalid = journal.document(ref + "X", "I", invalid_amount)
        external.expect_rejection(journal.methods[0], {journal.key: [invalid]},
                                  reference=invalid["external_id"], reason=r"сумм|amount|больше нуля")
        rows = external.rows(journal.methods[1], journal.key, {"external_id": invalid["external_id"]})
        check("Rad etilgan operatsiya saqlanmadi",
              [row["operation_id"] for row in rows if row["external_id"] == invalid["external_id"]], [])
        check("Kirim ID va raqami", journal.read(external, income), first)
        check("Chiqim ID va raqami", journal.read(external, expense), second)
        check_balance(journal, external, before, entries)
    return entries


def cash_journal(smartup, ref):
    state, _, setup = smartup
    with allure.step("1 · Alohida QA kassasi va so‘mdagi boshlang‘ich balans"):
        identity, code = qa_cashbox(state, setup)
        reason = operation_reason(state, setup, "6820")
        return Journal("cash", "Кассовые документы", identity, code, reason, "6820",
                          str(state["currency_id_uzb"]), counterparty(state, setup, ref))


def run_cash(smartup):
    ref = "QA" + uuid4().hex[:12]
    journal = cash_journal(smartup, ref)
    check_movements(smartup, journal, ref, received=20000, spent=6000, corrected=8000, invalid_amount=0)
