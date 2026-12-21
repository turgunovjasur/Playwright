"""Prepare the receiving branch for SCN-041 in the API setup data store."""
from contextlib import closing
from functools import partial

import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.setup_reporting import api_setup_case
from tests.api.core.state import SetupState
from tests.api.helpers.branches import ensure_cash_payment
from tests.api.helpers.license import receiver_license
from tests.api.helpers.operators import create_operator_person, operator_session
from tests.api.helpers.rooms import ensure_room_member
from tests.api.setup.test_01_legal_person import run_legal_person
from tests.api.setup.test_02_filial import run_filial
from tests.api.setup.test_03_room import run_room
from tests.api.setup.test_04_robot import run_robot
from tests.api.setup.test_06_user import run_user
from tests.api.setup.test_17_sector import run_sector
from tests.api.setup.test_22_warehouse import run_warehouse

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
                             ("user_person_id", create_operator_person), ("user_id", run_user)):
            if not state.values.get(key):
                prepare(state)
        api = state.admin()
        view = api.model("anor/mr/user_view", user_id=state["user_id"])
        require_fields(view, login=f"user-pw{state.code}", filial_names=f"filial-pw{state.code}", state="A")
    with allure.step("2 - B profiliga kirib asosiy ombor va naqd to‘lovni tekshirish"):
        with receiver_license(sender, state.code, state["user_id"]):
            operator_session(state)
            if not state.values.get("sector_id"):
                run_sector(state)
            run_warehouse(state)
            api = state.user()
            row = ensure_cash_payment(api)
            require_fields(row, state="A")
            state.save_id("payment_type_id", row["payment_type_id"])
            # The receipt lookup uses the operator's room, not just the branch catalog.
            for kind in ("warehouse", "payment_type"):
                ensure_room_member(api, state["room_id"], kind, state[kind + "_id"])


@api_setup_case
def test_25_interorg_receiver(api_setup):
    run_interorg_receiver(api_setup)
