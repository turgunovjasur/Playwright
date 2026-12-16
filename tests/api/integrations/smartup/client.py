"""Smartup public contracts. Keep the SFA project selected for this QA account."""
import json
import os
import re
from datetime import datetime
from zoneinfo import ZoneInfo

import allure

from tests.api.client import APIError
from tests.smoke.test_groups.test_visit_grup.flow_visit.base_api import BaseAPI
from utils.report_safety import safe_text


def now():
    return datetime.now(ZoneInfo("Asia/Tashkent"))


def evidence(title, **fields):
    text = json.dumps(fields, default=str, ensure_ascii=False)
    print(f"{title} · {text}", flush=True)
    allure.attach(text, name=title, attachment_type=allure.attachment_type.JSON)


def check(title, actual, expected):
    if actual != expected:
        raise APIError(f"{title} · kutilgan {expected!r}, olindi {actual!r}")


class ExternalAPI(BaseAPI):
    def __init__(self, state):
        super().__init__(state["url"])
        if self.base_url != "https://smartup.online" or state["company_code"] != "autotest":
            raise APIError("Select the signed Smartup Online autotest environment")
        self.session.auth = (f"user-pw{state.code}@{state['company_code']}", os.environ["USER_PASSWORD"])
        self.set_default_headers(project_code="trade", filial_id=state["filial_id"])

    def _exchange(self, endpoint, payload, *, expected_status=200):
        with allure.step(f"POST /b/{endpoint}"):
            response = self.post(f"b/{endpoint}", json=payload, allow_redirects=False)
            if response.status_code != expected_status:
                raise APIError(f"{endpoint} HTTP {response.status_code} · {safe_text(response.text[:300])}")
            try:
                result = response.json()
            except ValueError:
                raise APIError(f"{endpoint} · JSON javobi kelmadi") from None
            if not isinstance(result, dict):
                raise APIError(f"{endpoint} · javob shakli noto‘g‘ri")
            if result.get("error"):
                raise APIError(f"{endpoint} · {safe_text(str(result['error'])[:450])}")
            return result

    def call(self, endpoint, payload):
        result = self._exchange(endpoint, payload)
        if result.get("errors"):
            raise APIError(f"{endpoint} · {safe_text(str(result['errors'])[:450])}")
        return result

    def expect_rejection(self, endpoint, payload, *, reference, reason, accepted=0):
        """Require one specific business rejection and account for every successful row."""
        result = self._exchange(endpoint, payload)
        errors, successes = result.get("errors"), result.get("successes")
        if not isinstance(errors, list) or not isinstance(successes, list):
            raise APIError(f"{endpoint} · successes va errors ro‘yxatlari kerak")
        check("Muvaffaqiyatli qatorlar", len(successes), accepted)
        check("Rad etilgan qatorlar", len(errors), 1)
        error = errors[0]
        message = error["message"]
        evidence("Rad javobi", code=error["code"], reason=safe_text(message[:320]))
        check("Rad qilingan hujjat", str(error["code"]), reference)
        if not re.search(reason, message, re.IGNORECASE):
            raise APIError(f"{endpoint} · kutilmagan rad sababi · {safe_text(message[:320])}")
        return successes

    def expect_bad_request(self, endpoint, payload, *, code):
        result = self._exchange(endpoint, payload, expected_status=400)
        check("HTTP 400 · rad sababi", result["error_code"], code)
        if not result.get("message") or result.get("balance"):
            raise APIError(f"{endpoint} · noto‘g‘ri sana uchun izohli rad javobi kutilgan")
        evidence("Sana rad etildi", code=code, begin=payload["begin_date"], end=payload["end_date"])

    def rows(self, endpoint, key, payload):
        data = self.call(endpoint, payload)
        if not isinstance(data.get(key), list):
            raise APIError(f"{endpoint} · {key} ro‘yxati yo‘q")
        return data[key]
