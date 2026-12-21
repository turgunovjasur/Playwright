"""Prepare the receiving branch for SCN-041 in the API setup data store."""
from contextlib import closing
from functools import partial

import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.helpers.license import receiver_license
from tests.api.core.setup_reporting import api_setup_case
from tests.api.setup.test_01_legal_person import run_legal_person
from tests.api.setup.test_02_filial import run_filial
from tests.api.setup.test_03_room import run_room
from tests.api.setup.test_04_robot import run_robot
from tests.api.setup.test_05_natural_person import run_natural_person
from tests.api.setup.test_06_user import run_user
from tests.api.setup.test_12_change_password import run_change_password
from tests.api.setup.test_17_sector import run_sector
from tests.api.setup.test_22_warehouse import run_warehouse
from tests.api.core.state import SetupState

pytestmark = pytest.mark.api_setup


class ReceiverState(SetupState):
    """Checkpoint B's setup steps inside the sender's data store."""

    def __init__(self, sender):
        self.sender = sender
        values = dict(sender.values.get("receiver", {}))
        # Fresh setups use a distinct code derived from their unique sender.
        values.setdefault("code", "2" + str(sender.code))
        values.update(url=sender["url"], company_code=sender["company_code"])
        if str(values["code"]) == str(sender.code):
            raise ValueError("A va B filial kodlari bir xil")
        super().__init__(sender.path, values)

    def save(self, **values):
        self.values.update(values)
        self.sender.save(receiver=self.values)


def run_interorg_receiver(api_setup):
    with closing(ReceiverState(api_setup)) as state:
        state.save()
        prepare_receiver(api_setup.values, state)


def prepare_receiver(sender, state):
    """1. Prepare a distinct branch and account. 2. Verify receiver login, warehouse and cash."""
    with allure.step("1 - Qabul qiluvchi filial va unga bog‘langan operatorni tayyorlash"):
        for key, prepare in (("legal_person_id", partial(run_legal_person, include_bank=False)),
                             ("filial_id", run_filial),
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


@api_setup_case
def test_25_interorg_receiver(api_setup):
    run_interorg_receiver(api_setup)
