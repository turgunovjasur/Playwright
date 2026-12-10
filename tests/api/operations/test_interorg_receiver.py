"""One-time receiver setup for SCN-041, separate from the sender API baseline."""
from contextlib import closing
import json
import os
from pathlib import Path
import secrets
import sqlite3

import allure
import pytest

from scripts.api_setup_bridge import validate_api_baseline
from tests.api.client import require_fields
from tests.api.license import receiver_license
from tests.api.setup.test_01_legal_person import run_legal_person
from tests.api.setup.test_02_filial import run_filial
from tests.api.setup.test_03_room import run_room
from tests.api.setup.test_04_robot import run_robot
from tests.api.setup.test_05_natural_person import run_natural_person
from tests.api.setup.test_06_user import run_user
from tests.api.setup.test_12_change_password import run_change_password
from tests.api.setup.test_17_sector import run_sector
from tests.api.setup.test_22_warehouse import run_warehouse
from tests.api.state import INTERORG_RECEIVER_PATH, SetupState

pytestmark = [pytest.mark.api_operation, allure.epic("API"), allure.feature("SCN-041 qabul qiluvchi filial")]
ROOT = Path(__file__).resolve().parents[3]


def run_interorg_receiver(sender, state):
    """1. Prepare a distinct branch and account. 2. Verify receiver login, warehouse and cash."""
    with allure.step("1 - Qabul qiluvchi filial va unga bog‘langan operatorni tayyorlash"):
        for key, prepare in (("legal_person_id", run_legal_person), ("filial_id", run_filial),
                             ("room_id", run_room), ("robot_id", run_robot),
                             ("user_person_id", run_natural_person), ("user_id", run_user)):
            if not state.values.get(key):
                prepare(state)
        api = state.admin()
        view = api.model("anor/mr/user_view", user_id=state["user_id"])
        require_fields(view, login=f"user-pw{state.code}", filial_names=f"filial-pw{state.code}", state="A")
    with allure.step("2 - B profiliga kirib asosiy ombor va naqd to‘lovni tekshirish"):
        with receiver_license(sender, state.code, state["user_id"]):
            api = state.user()
            if api.call("biruni/m:session")["user"]["password_change_required"] == "Y":
                run_change_password(state)
            if not state.values.get("sector_id"):
                run_sector(state)
            run_warehouse(state)
            api = state.user()
            cash = ["name", "=", "Наличные деньги"]
            route = "anor/mkr/payment_type_list"
            if not api.table(route + ":table", ["payment_type_id"], filters=cash):
                row = api.one(route + "+attach:table", ["payment_type_id"], filters=cash)
                api.call(route + "+attach$attach", api.context(payment_type_id=[row["payment_type_id"]]))
            row = api.one(route + ":table", ["payment_type_id", "state"], filters=cash)
            require_fields(row, state="A")
            state.save_id("payment_type_id", row["payment_type_id"])
            # The receipt lookup uses the operator's room, not just the branch catalog.
            for kind in ("warehouse", "payment_type"):
                key = kind + "_id"
                table = "anor/mrf/room_attachment:table_" + kind
                data = {"room_id": state["room_id"], "attached": "Y"}
                match = [key, "=", state[key]]
                if not api.table(table, [key], filters=match, data=data):
                    api.one(table, [key], filters=match, data={**data, "attached": "N"})
                    api.call("anor/mrf/room_attachment$attach_" + kind,
                             api.context(room_id=state["room_id"], **{key: [state[key]]}))
                api.one(table, [key], filters=match, data=data)


@allure.title("SCN-041 uchun B filial va qabul qiluvchi operator")
def test_interorg_receiver():
    sender = validate_api_baseline(ROOT, os.environ)
    path = INTERORG_RECEIVER_PATH
    with closing(sqlite3.connect(path.with_suffix(".lock"))) as lock:
        lock.execute("BEGIN IMMEDIATE")
        if path.exists():
            values = json.loads(path.read_text(encoding="utf-8"))
            require_fields(values, url=sender["url"], company_code=sender["company_code"])
        else:
            values = {"url": sender["url"], "company_code": sender["company_code"],
                      "code": str(100000 + secrets.randbelow(900000))}
        if values["code"] == str(sender["code"]):
            raise ValueError("A va B filial kodlari bir xil")
        with closing(SetupState(path, values)) as state:
            state.save()
            run_interorg_receiver(sender, state)
