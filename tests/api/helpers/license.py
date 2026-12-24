"""Manage individual memberships of the baseline ERP license."""
from contextlib import ExitStack, contextmanager, closing
from hashlib import sha256
import os
from pathlib import Path
import sqlite3
from tempfile import gettempdir

import allure

from tests.api.core.client import APIError, SmartupAPI, positive_id, require_fields
from tests.api.helpers.operators import verify_active_operator
from utils.helper_utils import setup_license_policy_disabled


LICENSE_TABLE = "biruni/kl/license_list:table_license"


def read_licenses(api, statuses, *, sort=None):
    return api.table(
        LICENSE_TABLE, ["license_id", "license_name", "status"],
        filters=["status", "=", list(statuses)], sort=sort,
    )


def read_license_users(api, license_id, fields):
    return api.table(
        "biruni/kl/license_user_list:table", fields,
        data={"license_id": license_id, "attached": "Y", "filter_license_id": None},
    )


@contextmanager
def _admin_session(baseline):
    with closing(SmartupAPI(baseline["url"])) as api:
        api.login(f"admin@{baseline['company_code']}", os.environ["COMPANY_PASSWORD"])
        api.use_filial(api.admin_filial_id)
        yield api


@contextmanager
def license_admin(baseline):
    license_id = positive_id(baseline["license_id"])
    key = "|".join((baseline["url"].rstrip("/"), str(baseline["company_code"]), license_id))
    lock = Path(gettempdir()) / ("smartup-license-" + sha256(key.encode()).hexdigest() + ".lock")
    with closing(sqlite3.connect(lock, timeout=30)) as connection:
        # Keep a temporary handoff exclusive until the owner gets the seat back.
        connection.execute("BEGIN IMMEDIATE")
        with _admin_session(baseline) as api:
            row = api.one(LICENSE_TABLE, ["license_name", "status"],
                          filters=["license_id", "=", license_id])
            require_fields(row, license_name="ERP users", status="A")
            yield api, license_id


def members(api, license_id):
    return {str(row["user_id"]) for row in read_license_users(api, license_id, ["user_id"])}


def _set_member(api, license_id, user, attached):
    if (user in members(api, license_id)) == attached:
        return
    action = "attach" if attached else "detach"
    api.call("biruni/kl/license_user_list$" + action,
             {"license_id": license_id, "user_id": user if attached else [user]})
    if (user in members(api, license_id)) != attached:
        raise APIError(f"License {license_id}: {action} for user {user} could not be verified")


def run_change_license(api, license_id, *, source=None, target=None):
    """1. Check named accounts. 2. Change their membership. 3. Read back the result."""
    source = positive_id(source) if source is not None else None
    target = positive_id(target) if target is not None else None
    if source == target:
        raise ValueError("Provide a source, a target, or two distinct users")
    with allure.step("1 - Litsenziyaning hozirgi egalarini tekshirish"):
        before = members(api, license_id)
        if source and target:
            if source not in before and target in before:
                return
            if source not in before or target in before:
                raise APIError("Transfer requires the source alone to hold the seat")
    try:
        if source:
            with allure.step("2 - Litsenziyani ko‘rsatilgan foydalanuvchidan olish"):
                _set_member(api, license_id, source, False)
        if target:
            with allure.step("3 - Litsenziyani ko‘rsatilgan foydalanuvchiga berish"):
                _set_member(api, license_id, target, True)
        after = members(api, license_id)
        if (source and source in after) or (target and target not in after):
            raise APIError("Requested license assignment could not be verified")
    except Exception:
        # A timed-out POST may have succeeded. Reconcile from the server first.
        with allure.step("Xatodan keyin dastlabki bog‘lanishni tiklash"):
            for user in (target, source):
                if user:
                    _set_member(api, license_id, user, user in before)
        raise


@contextmanager
def receiver_license(baseline, receiver_code, receiver_id):
    source = positive_id(baseline["user_id"])
    target = positive_id(receiver_id)
    if source == target:
        raise APIError("The receiving operator must differ from the sender")
    with ExitStack() as stack:
        if setup_license_policy_disabled(baseline):
            api = stack.enter_context(_admin_session(baseline))
            license_id = None
        else:
            api, license_id = stack.enter_context(license_admin(baseline))
        verify_active_operator(api, target, receiver_code)
        if license_id is None:
            yield
            return
        if source not in members(api, license_id):
            raise APIError("Expected the sending QA user to hold the license before the handoff")
        run_change_license(api, license_id, source=source, target=target)
        try:
            yield
        finally:
            run_change_license(api, license_id, source=target, target=source)
