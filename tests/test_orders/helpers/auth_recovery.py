"""Order auth recovery; business requests are never replayed here.

An active license assignment is checked before one password confirmation.
Revoked/expired licenses and a repeated denial remain visible failures.
"""
from datetime import datetime, timezone
import json
import os
from time import sleep
from pathlib import Path

import allure

from tests.api.helpers.license import members, read_licenses
from tests.api.helpers.operators import verify_active_operator
from utils.helper_utils import setup_license_policy_disabled
from tests.api.core.client import APIError, SmartupAPI
from tests.api.core.state import SetupState
from tests.runners.helpers.session_recovery import recover_session
from tests.runners.helpers.environment import ModuleEnvironmentError, classify_login_error, is_license_denial


def _record(directory, event):
    event = {"time_utc": datetime.now(timezone.utc).isoformat(), **event}
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "auth-recovery.jsonl"
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(event, ensure_ascii=False) + "\n")
    if event.get("status") == "recovered":
        allure.dynamic.tag("session-recovered")
    allure.attach(json.dumps(event, ensure_ascii=False, indent=2),
                  "Sessiyani tiklash — urinish va natija",
                  allure.attachment_type.JSON)


def verify_license(baseline, directory):
    """Read the exact setup license and membership; never attach/detach users."""
    state = SetupState(Path(directory) / "auth-check-state.json", dict(baseline))
    try:
        api = state.admin(head_filial=True)
        if setup_license_policy_disabled(baseline):
            verify_active_operator(api, baseline["user_id"], baseline["code"])
            event = {"kind": "operator_check", "user_id": str(baseline["user_id"]),
                     "license_policy_disabled": True}
            _record(directory, event)
            return event
        rows = read_licenses(api, ["A", "P"])
        matches = [row for row in rows
                   if str(row["license_id"]) == str(baseline["license_id"])
                   and row["license_name"] == "ERP users" and row["status"] == "A"]
        event = {"license_id": str(baseline["license_id"]),
                 "user_id": str(baseline["user_id"]),
                 "active": len(matches) == 1, "attached": False}
        if matches:
            event["attached"] = str(baseline["user_id"]) in members(api, baseline["license_id"])
        _record(directory, {"kind": "license_check", **event})
        if not event["active"] or not event["attached"]:
            raise ModuleEnvironmentError("Test user litsenziyasi faol emas yoki userdan uzilgan. "
                           "Qayta login va avtomatik biriktirish bajarilmadi.")
        return event
    finally:
        state.close()


class ModuleSetupState(SetupState):
    """Only business preparations opt in; API setup and UI stay unchanged."""

    def admin(self, *, head_filial=False):
        try:
            return super().admin(head_filial=head_filial)
        except APIError as error:
            classify_login_error(error)
            raise

    def user(self, *, fresh=False):
        if not fresh and "user" in self.clients:
            return self.clients["user"].use_filial(self["filial_id"])
        api = self.clients.get("user") or SmartupAPI(self["url"])
        directory = self.path.parent
        recovery_kind = None
        try:
            try:
                info = api.login(f"user-pw{self.code}@{self['company_code']}",
                                 os.environ["USER_PASSWORD"])
            except APIError as error:
                if str(error) == "POST biruni/s$log_in: HTTP 500":
                    recovery_kind = "api_login_500"
                    _record(directory, {"kind": recovery_kind, "status": "observed",
                                        "endpoint": "biruni/s$log_in", "wait_seconds": 15})
                    step = "Login HTTP 500 — 15 soniyadan so‘ng bir marta qayta kirish"
                    sleep(15)
                elif is_license_denial(error, "biruni/m:session"):
                    recovery_kind = "api_login_401"
                    _record(directory, {"kind": recovery_kind, "status": "observed",
                                        "endpoint": "biruni/m:session"})
                    verify_license(self.values, directory)
                    step = "Kirish shartlari tekshirildi — ayni cookie bilan bir marta qayta kirish"
                else:
                    raise
                with allure.step(step):
                    info = api.login(f"user-pw{self.code}@{self['company_code']}",
                                     os.environ["USER_PASSWORD"])
            if str(info["user"]["user_id"]) != str(self["user_id"]):
                raise ModuleEnvironmentError("Qayta kirgan user API setup useriga mos emas")
            if recovery_kind:
                _record(directory, {"kind": recovery_kind, "status": "recovered",
                                    "user_id": str(self["user_id"]),
                                    "business_requests_replayed": 0})
            self.clients["user"] = api
            return api.use_filial(self["filial_id"])
        except Exception as error:
            if recovery_kind:
                _record(directory, {"kind": recovery_kind, "status": "failed",
                                    "error_type": type(error).__name__})
            api.close()
            self.clients.pop("user", None)
            classify_login_error(error)
            raise


def order_session_recovery(page, baseline, directory, *, on_authenticated=None):
    """Bind the reusable controller to the setup user and Order evidence sink."""
    return recover_session(
        page, server=baseline["url"], user_id=baseline["user_id"], filial_id=baseline["filial_id"],
        display_name=f"natural_person-pw{baseline['code']}",
        password=lambda: os.environ["USER_PASSWORD"],
        verify_license=lambda: verify_license(baseline, directory),
        record=lambda event: _record(directory, event),
        on_authenticated=on_authenticated,
    )
