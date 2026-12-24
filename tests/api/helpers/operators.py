"""Staff, user identities and first login for setup and business test branches."""
import allure

from tests.api.core.client import positive_id, require_fields
from tests.api.helpers.clients import verify_person


def verify_active_operator(api, user_id, code, **expected):
    user = api.model("anor/mr/user_view", user_id=positive_id(user_id))
    require_fields(user, login=f"user-pw{code}", state="A", **expected)


def staff_role(api, title="Админ"):
    return api.one("anor/mrf/robot+add:roles", ["role_id", "name"], filters=["name", "=", title])


def prepare_staff(api, state, *, existing=None):
    robot = state.send(api, "robot") if existing is None else existing
    state.save_id("robot_id", robot["robot_id"])


def verify_staff(api, state, *, room, **fields):
    view = api.model("anor/mrf/robot_view", robot_id=state["robot_id"])
    require_fields(view, name=f"robot-pw{state.code}", room_names=room, role_names="Админ", state="A", **fields)


def create_operator_person(state):
    with allure.step("1 - Create the natural person for the new user"):
        api = state.admin()
        result = state.send(api, "natural_person")
        state.save_id("user_person_id", result["person_id"])
    with allure.step("2 - Verify person name, code and state"):
        verify_person(api, state["user_person_id"], name=f"natural_person-pw{state.code}", code=f"c_n_p_pw{state.code}")


def verify_operator(api, user_id, *, login, person, staff, branch):
    view = api.model("anor/mr/user_view", user_id=user_id)
    require_fields(view, login=login, person_name=person, robot_names=staff, filial_names=branch, state="A")
    return view


def prepare_setup_operator(api, state, *, existing=None):
    user = state.send(api, "user", user_id=state["user_person_id"]) if existing is None else existing
    state.save_id("user_id", user["user_id"])


def verify_setup_operator(api, state, branch):
    verify_operator(api, state["user_id"], login=f"user-pw{state.code}", person=f"natural_person-pw{state.code}",
                    staff=f"robot-pw{state.code}", branch=branch)


def change_initial_password(state):
    """The setup test requires a first login and must fail if it has already been confirmed."""
    with allure.step("1 - Login as the newly created user"):
        api = state.user()
        info = api.call("biruni/m:session")
        require_fields(info["user"], password_change_required="Y")
    with allure.step("2 - Confirm the initial password through the observed endpoint"):
        state.send(api, "change_password")
    with allure.step("3 - Authenticate again and verify access to the user dashboard"):
        api = state.user(fresh=True)
        api.call("trade/intro/dashboard:model", api.context())
        info = api.call("biruni/m:session")
        require_fields(info["user"], password_change_required="N")
    return api, info


def operator_session(state):
    """A resumed operator may already have confirmed their password."""
    api = state.user()
    info = api.call("biruni/m:session")
    if info["user"]["password_change_required"] == "Y":
        return change_initial_password(state)
    return api, info
