"""Smartup public contracts. Keep the SFA project selected for this QA account."""
import json
import os
import re
from contextlib import closing, contextmanager
from datetime import datetime
from decimal import Decimal
from threading import Event
from time import monotonic
from zoneinfo import ZoneInfo

import allure

from tests.api.core.client import (
    APIError, BaseAPI, LicenseSessionDenied, SmartupAPI, license_session_denied, require_fields,
)
from tests.api.helpers.license import license_admin, members
from tests.api.core.qa_environment import require_qa_environment
from tests.api.core.state import CONTRACTS, SetupState
from tests.smoke.test_groups.test_visit_grup.flow_visit.base_api import APIRateLimitError, DEFAULT_API_TIMEOUT
from utils.api_evidence import record_check, redact
from utils.http_reporting import public_method
from utils.report_safety import safe_text


def now():
    return datetime.now(ZoneInfo("Asia/Tashkent"))


def evidence(title, **fields):
    text = json.dumps(redact(fields), default=str, ensure_ascii=False)
    print(f"{title} · {text}", flush=True)
    allure.attach(text, name=title, attachment_type=allure.attachment_type.JSON)


def check(title, actual, expected):
    record_check(title, actual, expected, actual == expected)
    if actual != expected:
        raise APIError(f"{title} · kutilgan {expected!r}, olindi {actual!r}")


def records(reply, key, required=()):
    rows = reply.get(key)
    if not isinstance(rows, list):
        raise APIError(f"{key} · ro‘yxat kutilgan")
    fields = set(required)
    for row in rows:
        if not isinstance(row, dict) or not fields.issubset(row):
            raise APIError(f"{key} · kutilgan maydonlar {required}")
    return rows


def one(reply, key, **expected):
    """Match identifiers exactly and compare numeric expectations without rounding."""
    rows = records(reply, key, expected)
    check(f"{key} · yagona natija", len(rows), 1)
    for field, value in expected.items():
        if isinstance(value, (int, Decimal)):
            check(field, Decimal(str(rows[0][field])), value)
        else:
            require_fields(rows[0], **{field: value})
    return rows[0]


def accepted(reply, *, code=None):
    check("Rad etilganlar", records(reply, "errors"), [])
    row = one(reply, "successes")
    if code is not None:
        require_fields(row, code=code)
    return row


def import_one(api, method, key, item):
    """Submit one document exactly once and require a single acknowledgement."""
    return accepted(method(api, {key: [item]}))


def read_after_import(read, ready, *, pending=None):
    """Poll only the export. Opt in to one exact (endpoint, status, error code)."""
    started = monotonic()
    deadline = started + DEFAULT_API_TIMEOUT[0]
    pause = Event()
    # Read immediately, then back off to avoid exhausting the per-method API quota.
    delays = (0, 0.5, 1, 2, 4, 4, 4, 4, 4)
    for attempt, delay in enumerate(delays, 1):
        if delay:
            if monotonic() + delay >= deadline:
                break
            pause.wait(delay)
        with allure.step(f"Eksportda yozuvni tekshirish · {attempt}/{len(delays)}"):
            try:
                result = read()
            except PublicHTTPError as error:
                if (error.endpoint, error.status, error.code) != pending:
                    raise
                result = error
                continue
            if ready(result):
                if attempt > 1:
                    evidence("Eksport yangilandi", attempts=attempt, seconds=round(monotonic() - started, 2))
                return result
    if isinstance(result, PublicHTTPError):
        raise result
    # Keep the last response so the scenario reports its specific expected/actual values.
    return result


def one_after_import(api, method, key, filters, **expected):
    """A missing ID may return an unrelated document until the import becomes visible."""
    identifier = "external_id" if "external_id" in filters else "person_code"
    value = filters[identifier]

    def visible(response):
        return any(row.get(identifier) == value for row in records(response, key))

    reply = read_after_import(lambda: method(api, filters), visible)
    # Keep the entire response. Extra rows must still fail the single-row assertion.
    return one(reply, key, **{**expected, identifier: value})


def exported(api, method, key, reference, *, ready=None):
    def read():
        rows = api.rows(method, key, {"external_id": reference})
        return [r for r in rows if r.get("external_id") == reference]

    def available(matches):
        # Duplicate IDs are a contract failure, not a propagation delay.
        return len(matches) > 1 or (len(matches) == 1 and (ready is None or ready(matches[0])))

    matching = read_after_import(read, available)
    check(f"{key} · {reference} saqlangan hujjatlar soni", len(matching), 1)
    return matching[0]


def exported_order(api, method, order_id, status, *, ready=None):
    def available(rows):
        if not rows:
            return False
        # A previous version of the same order can have the same status.
        if len(rows) != 1 or str(rows[0]["deal_id"]) != str(order_id):
            return True
        return rows[0]["status"] == status and (ready is None or ready(rows[0]))

    rows = read_after_import(lambda: api.rows(method, "order", {"deal_id": order_id}), available)
    check("Buyurtma ID bo‘yicha", len(rows), 1)
    require_fields(rows[0], deal_id=order_id, status=status)
    return rows[0]


class IntegrationState(SetupState):
    """Only Smartup integration users opt in to license session recovery."""

    def _new_user_client(self):
        return IntegrationSession(self)

    def create_supplier(self, setup, code, **fields):
        """Reconcile a denied QA supplier save by its unique code before any second write."""
        supplier = dict(name=code, code=code, is_supplier="Y", **fields)
        try:
            return self.send(setup, "legal_person", **supplier)
        except LicenseSessionDenied as error:
            setup.recover_license(CONTRACTS["legal_person"]["endpoint"], error)

        table = "anor/mr/person/legal_person_list:table"
        columns = ["person_id", "code", "name", "state"]
        query = dict(filters=["code", "=", code], data={})
        rows = setup.table(table, columns, **query)
        if not rows:
            created = self.send(setup, "legal_person", **supplier)
            row = setup.one(table, columns, **query)
            require_fields(row, person_id=created["person_id"])
        elif len(rows) == 1:
            row = rows[0]
        else:
            raise APIError("Bir xil kodli bir nechta QA yetkazib beruvchi topildi")
        require_fields(row, code=code, name=code, state="A")
        saved = setup.model("anor/mr/person/legal_person+edit", person_id=row["person_id"])
        require_fields(saved, person_id=row["person_id"], code=code, name=code, state="A", is_supplier="Y")
        if fields.get("details"):
            require_fields(saved["details"], **fields["details"])
        return row


class IntegrationSession(SmartupAPI):
    def __init__(self, state):
        super().__init__(state["url"])
        self.state = state
        self.reauthenticated = False

    def call(self, endpoint, payload=None, *, timeout=None):
        try:
            return super().call(endpoint, payload, timeout=timeout)
        except LicenseSessionDenied as error:
            # Allow only Biruni table reads and models. Never replay a business write,
            # login, public import or payment, even if it returns the same denial.
            operation = endpoint.partition(":")[2]
            if "$" in endpoint or not (operation in {"table", "model"} or operation.startswith("table_")):
                raise
            self.recover_license(endpoint, error)
            return super().call(endpoint, payload, timeout=timeout)

    def recover_license(self, endpoint, error):
        """Refresh the same QA session once. The caller must reconcile any write."""
        if self.reauthenticated:
            raise APIError(f"{endpoint} · Sessiya tiklangach ERP litsenziyasi yana rad etildi") from error
        with allure.step(f"HTTP 401 · ERP litsenziyasini va sessiyani tekshirish · {endpoint}"):
            user = str(self.state["user_id"])
            filial = str(self.state["filial_id"])
            if self.user_id != user or self.filial_id != filial:
                raise APIError("Sessiya QA foydalanuvchisi yoki filialiga mos emas") from error
            with license_admin(self.state.values) as (admin, license_id):
                if user not in members(admin, license_id):
                    raise APIError("Faol ERP litsenziyasi QA foydalanuvchisiga biriktirilmagan") from error
                self.reauthenticated = True
                if self.state.user(fresh=True) is not self or self.filial_id != filial:
                    raise APIError("Qayta kirishda sessiya yoki filial o‘zgardi") from error


class PublicHTTPError(APIError):
    """Keep the Smartup error code separate from translated or redacted text."""

    def __init__(self, message, endpoint, response):
        super().__init__(message)
        self.endpoint = endpoint
        self.status = response.status_code
        self.license_denied = license_session_denied(response)
        try:
            body = response.json()
        except ValueError:
            body = None
        self.code = body.get("error_code") if isinstance(body, dict) else None


class ExternalAPI(BaseAPI):
    # Company forms are checked before the user's action permissions.
    _access_requirements = {
        "trade/api/v3/tdeal/order$export": (
            "Kompaniyaga «Заказы(v3)» formasini biriktirish, formalarni qayta generatsiya qilish "
            "va roldagi «Экспорт» huquqini tekshiring"
        ),
        **dict.fromkeys(("anor/mxsx/mdeal/marking_code$export",
                         "anor/mxsx/mkw/marking_disaggregation$disaggregate"),
                        "Oddiy filialda mm moduli, Marking litsenziyasi va amal huquqini tekshiring"),
    }

    def __init__(self, state):
        super().__init__(state["url"])
        self.environment = require_qa_environment(state)
        self.user_id = str(state["user_id"])
        self.session.auth = (f"user-pw{state.code}@{state['company_code']}", os.environ["USER_PASSWORD"])
        self.set_default_headers(project_code="trade", filial_id=state["filial_id"])

    @contextmanager
    def export_session(self):
        """Log in directly on the API host. Keep browser cookies and Basic auth out of the export."""
        with closing(SmartupAPI(self.environment.export_url)) as session:
            info = session.login(*self.session.auth)
            check("Eksport foydalanuvchisi", session.user_id, self.user_id)
            filial = str(self.default_headers["filial_id"])
            filials = {str(f[0]) for p in info.get("projects", []) if p.get("code") == session.project_code
                       for f in p.get("filials", [])}
            check("Eksport filialiga kirish", filial in filials, True)
            evidence("Sessiyali eksport", host=session.base_url, filial=filial, user_id=session.user_id)
            yield session.use_filial(filial)

    def _exchange(self, endpoint, payload, *, expected_status=200, headers=None):
        with allure.step(f"POST /b/{endpoint}"), public_method(expected_status):
            try:
                response = self.post(f"b/{endpoint}", json=payload, headers=headers, allow_redirects=False)
            except APIRateLimitError as exc:
                evidence("HTTP 429", endpoint=endpoint, time=now().isoformat(), retry_after=exc.retry_after)
                raise
            if response.status_code != expected_status:
                hint = self._access_requirements.get(endpoint) if response.status_code == 403 else None
                message = f"{endpoint} HTTP {response.status_code} · {safe_text(response.text[:300])}"
                raise PublicHTTPError(f"{message} · {hint}" if hint else message, endpoint, response)
            try:
                result = response.json()
            except ValueError:
                raise APIError(f"{endpoint} · JSON javobi kelmadi") from None
            if not isinstance(result, dict):
                raise APIError(f"{endpoint} · javob shakli noto‘g‘ri")
            if result.get("error"):
                raise APIError(f"{endpoint} · {safe_text(str(result['error'])[:450])}")
            limits = result.get("limits")
            if isinstance(limits, dict) and "has_limit" in limits:
                fields = ("has_limit", "limit_quant", "request_quant", "left_limit_quant",
                          "object_count", "day_range_limit")
                evidence("API limiti", endpoint=endpoint, **{k: limits[k] for k in fields if k in limits})
            return result

    def call(self, endpoint, payload, *, headers=None, allow_errors=False, expected_status=200):
        result = self._exchange(endpoint, payload, headers=headers, expected_status=expected_status)
        if "errors" in result:
            errors = records(result, "errors")
            if errors and not allow_errors:
                raise APIError(f"{endpoint} · {safe_text(str(errors)[:450])}")
        return result

    def expect_rejection(self, method, payload, *, reason, reference=None, accepted=0,
                         allow_missing_reference=False):
        """Require one specific business rejection and account for every successful row."""
        result = method(self, payload, allow_errors=True)
        successes = records(result, "successes")
        check("Muvaffaqiyatli qatorlar", len(successes), accepted)
        error = one(result, "errors")
        message = error.get("message")
        if not isinstance(message, str) or not message.strip():
            raise APIError(f"{method.__name__} · rad etish sababi bo‘sh")
        evidence("Rad javobi", code=error.get("code"), reason=safe_text(message[:320]))
        if reference is not None and (not allow_missing_reference or "code" in error):
            check("Rad qilingan hujjat", str(error.get("code")), str(reference))
        matches = re.search(reason, message, re.IGNORECASE)
        record_check("Rad etish sababi", message, reason, bool(matches))
        if not matches:
            raise APIError(f"{method.__name__} · kutilmagan rad sababi · {safe_text(message[:320])}")
        return successes

    def expect_bad_request(self, method, payload, *, code):
        result = method(self, payload, expected_status=400)
        check("HTTP 400 · rad sababi", result["error_code"], code)
        if not result.get("message") or result.get("balance"):
            raise APIError(f"{method.__name__} · noto‘g‘ri sana uchun izohli rad javobi kutilgan")
        evidence("Sana rad etildi", code=code, begin=payload["begin_date"], end=payload["end_date"])

    def rows(self, method, key, payload):
        return records(method(self, payload), key)
