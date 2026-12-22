"""Select the sole setup client or prepare a new client in an already populated room."""
from copy import deepcopy

import allure

from tests.api.helpers.rooms import room_rows
from tests.regression.test_orders.helpers.auth_recovery import RegressionSetupState
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client


def prepare_offset_client(baseline, directory):
    with allure.step("Ish zonasida setup mijozi va boshqa mijozlar borligini tekshirish"):
        state = RegressionSetupState(directory / "offset-room.json", deepcopy(baseline))
        try:
            clients = room_rows(state.user(), baseline["room_id"], "natural_person")
        finally:
            state.close()
        identity = str(baseline["client_person_id"])
        name = f"natural_client-pw{baseline['code']}"
        if not any(str(row["person_id"]) == identity and row["name"] == name for row in clients):
            raise AssertionError("Setup mijozi ish zonasida topilmadi")
        if len(clients) == 1:
            return {"status": "passed", "name": name, "person_id": identity, "autofill": True}
    return prepare_order_client(baseline, purpose="payment", kind="manual", directory=directory)
