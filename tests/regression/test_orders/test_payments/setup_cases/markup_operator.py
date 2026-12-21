"""One dedicated QA staff member for posting orders in the VAT fixture branch."""
from contextlib import closing, contextmanager

import allure

from tests.api.core.client import APIError, positive_id, require_fields
from tests.api.helpers.license import receiver_license
from tests.api.setup.test_05_natural_person import run_natural_person
from tests.api.setup.test_12_change_password import run_change_password
from tests.api.core.state import SetupState
from tests.regression.helpers.retry.reconcile import exact_row
from tests.shared.authorization import authorization
from tests.shared.nps_survey import handle_nps_survey


def prepare_operator(local, branch, room, directory):
    """1. Resolve only the QA robot. 2. Verify a single-branch Admin login."""
    if not branch.startswith("QA-"):
        raise APIError("Ustama testi faqat alohida QA filialida ishlaydi")
    code = "47" + positive_id(local["filial_id"])
    values = {k: local[k] for k in ("url", "company_code", "filial_id", "room_id")}
    with closing(SetupState(directory / "markup-operator.json", dict(values, code=code))) as state:
        api = state.admin()
        role = api.one("anor/mrf/robot+add:roles", ["role_id"], filters=["name", "=", "Админ"])
        state.save_id("role_id", role["role_id"])
        robot = exact_row(api, "anor/mrf/robot_list:table", "robot_id", "code", "c_rb_pw" + code)
        if not robot:
            robot = state.send(api, "robot")
        state.save_id("robot_id", robot["robot_id"])
        require_fields(api.model("anor/mrf/robot_view", robot_id=state["robot_id"]),
                       name="robot-pw" + code, room_names=room, role_names="Админ", state="A")
        person = exact_row(api, "anor/mr/person/natural_person_list:table", "person_id", "code", "c_n_p_pw" + code)
        if not person:
            run_natural_person(state)
        else:
            state.save_id("user_person_id", person["person_id"])
            require_fields(api.model("anor/mr/person/natural_person_view", person_id=state["user_person_id"]),
                           name="natural_person-pw" + code, state="A")
        login = "user-pw" + code
        users = api.table("anor/mr/user_list:table", ["user_id", "login"])
        matches = [row for row in users if row["login"].split("@")[0] == login]
        if len(matches) > 1:
            raise APIError("QQSli filialda operator yagona bo‘lishi kerak")
        user = matches[0] if matches else state.send(api, "user", user_id=state["user_person_id"])
        state.save_id("user_id", user["user_id"])
        if state["user_id"] != state["user_person_id"]:
            raise APIError("QQS operatori yaratilgan shaxsga mos emas")
        require_fields(api.model("anor/mr/user_view", user_id=state["user_id"]), login=login,
                       person_name="natural_person-pw" + code, robot_names="robot-pw" + code,
                       filial_names=branch, state="A")
        return state.values


@contextmanager
def posting_session(page, baseline, operator, directory):
    """Borrow the same ERP seat only for this branch, including failure cleanup."""
    with receiver_license(baseline, operator["code"], operator["user_id"]):
        with closing(SetupState(directory / "posting.json", operator)) as state:
            with allure.step("QQSli filialning Админ rolli operatori bilan kirish"):
                if state.user().call("biruni/m:session")["user"]["password_change_required"] == "Y":
                    run_change_password(state)
                authorization(page, who="user", code=state.code)
                handle_nps_survey(page, action="close")
            yield
