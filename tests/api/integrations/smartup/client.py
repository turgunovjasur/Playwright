"""Smartup public contracts. Keep the SFA project selected for this QA account."""
import json
import os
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

    def call(self, endpoint, payload):
        with allure.step(f"POST /b/{endpoint}"):
            response = self.post(f"b/{endpoint}", json=payload, allow_redirects=False)
            if response.status_code != 200:
                raise APIError(f"{endpoint} HTTP {response.status_code} · {safe_text(response.text[:300])}")
            try:
                result = response.json()
            except ValueError:
                raise APIError(f"{endpoint} · JSON javobi kelmadi") from None
            if not isinstance(result, dict):
                raise APIError(f"{endpoint} · javob shakli noto‘g‘ri")
            error = result.get("error") or result.get("errors")
            if error:
                raise APIError(f"{endpoint} · {safe_text(str(error)[:450])}")
            return result

    def rows(self, endpoint, key, payload):
        data = self.call(endpoint, payload)
        if not isinstance(data.get(key), list):
            raise APIError(f"{endpoint} · {key} ro‘yxati yo‘q")
        return data[key]
