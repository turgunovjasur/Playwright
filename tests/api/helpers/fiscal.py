"""Bind only a new synthetic QA vehicle. No sales or fiscal receipts are submitted."""
from contextlib import closing, contextmanager
import os
from pathlib import Path
import sqlite3
from tempfile import gettempdir
from uuid import UUID

import pytest

from tests.api.core.client import APIError, positive_id, require_fields
from tests.api.core.endpoints import logistics
from tests.api.core.public_client import accepted, check


def qa_register(state, setup):
    """Only use a dedicated provider-issued Arca QA courier, never a local ERP terminal."""
    name = "QA" + state.code
    directory = "anor/mrf/fiscal_cash_register_list:arca_cash_registers"
    fields = ["cash_register_id", "name", "courier_id", "is_self_shipment", "state"]
    rows = setup.table(directory, fields, filters=["name", "=", name])
    if not rows:
        pytest.skip(f"{state['filial_name']} filialiga Arca orqali sinxronlangan {name} sinov kassasi kerak")
    check("QA kassa nomi noyob", len(rows), 1)
    register = rows[0]
    require_fields(register, name=name, is_self_shipment="N")
    if register["state"] != "A":
        pytest.skip(f"{name} sinov kassasi faol emas")
    identity = positive_id(register["cash_register_id"])
    courier = str(register["courier_id"] or "").strip()
    try:
        courier_id = UUID(courier)
    except ValueError:
        raise APIError("Arca kuryeri uchun courier_id UUID bo‘lishi kerak") from None
    expected = os.getenv("SMARTUP_QA_ARCA_COURIER_ID")
    if expected and courier_id != UUID(expected):
        raise APIError("Kassa ajratilgan QA kuryeriga mos emas")
    check("Arca kuryeri noldan farqli UUID", courier_id.int != 0, True)
    for row in setup.table("anor/mrf/van_list:table", ["van_id"]):
        van = setup.model("anor/mrf/van+edit", van_id=row["van_id"])
        if str(van["cash_register_id"]) == identity:
            pytest.skip(f"{name} kassasi boshqa furgonga bog‘langan")
    return identity, courier


def new_van(setup, code):
    """Create our own empty vehicle and read the actual binding back from the ERP model."""
    setup.call("anor/mrf/van+add:save", {"code": code, "van_number": code, "name": code, "carrying": "1000",
                                         "state": "A", "van_kind": "C", "user_ids": []})
    row = setup.one("anor/mrf/van_list:table", ["van_id", "name"], filters=["code", "=", code])
    require_fields(row, name=code)
    van = positive_id(row["van_id"])

    def linked(*, initial=False):
        model = setup.model("anor/mrf/van+edit", van_id=van)
        if initial and model["uz_module_enabled"] != "Y":
            pytest.skip("QA filialida fiskal kassa uchun uz moduli kerak")
        require_fields(model, code=code, uz_module_enabled="Y")
        return str(model["cash_register_id"] or "")

    check("QA furgoni bo‘sh", linked(initial=True), "")
    return van, linked


@contextmanager
def isolated_van(smartup, code):
    """Serialize local runners from the initial check until the QA register is free again."""
    state, api, setup = smartup
    lock = Path(gettempdir()) / f"smartup-arca-{state['company_code']}.lock"
    with closing(sqlite3.connect(lock, timeout=30)) as db:
        try:
            db.execute("BEGIN IMMEDIATE")
        except sqlite3.OperationalError as exc:
            if getattr(exc, "sqlite_errorcode", None) == sqlite3.SQLITE_BUSY:
                pytest.skip("Shu kompaniyaning QA kassasi bilan boshqa sinov ishlayapti")
            raise
        register, courier = qa_register(state, setup)
        van, linked = new_van(setup, code)
        with _binding(api, register, courier, van, linked) as binding:
            yield binding


@contextmanager
def _binding(api, register, courier, van, linked):
    attach = {"data": [{"van_id": van, "cash_register_id": courier, "cash_register_kind": "A"}]}
    detach = {"vans": [{"van_id": van}]}
    try:
        yield van, register, linked, attach, detach
    finally:
        current = linked()
        if current == register:
            accepted(logistics.logistics_detach_cash_register(api, detach), code=van)
        elif current:
            raise APIError("QA furgoniga boshqa kassa ulangan. U ajratilmadi")
        check("Dastlabki holat tiklandi", linked(), "")
