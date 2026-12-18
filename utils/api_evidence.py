"""Per-test API evidence. Reporting never makes an HTTP request or decides pass/fail."""
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
import json
import logging
import re
from urllib.parse import urlsplit

import allure

from utils.report_safety import safe_text, safe_url


_current = ContextVar("api_evidence", default=None)
_private = re.compile(
    r"password|passwd|passphrase|пароль|secret|token|auth|cookie|session|api_?key|private_?key|"
    r"signature|credential|csrf|^login$|e_?mail|phone|mobile|passport|pinfl|birth|address|"
    r"bank_account|account_number|card_number|photo|base64|^inn$|^tin$|^pin$|^pwd$|^pass$",
    re.I,
)
_suspicious = re.compile(r"@|://|bearer |basic |password|session|secret|token|cookie|authorization|api.?key|пароль|sk-", re.I)
_headers = {"accept", "content-type", "content-length", "content-encoding", "date", "retry-after",
            "project_code", "filial_id", "lang_code", "limit", "offset", "x-request-id"}


def redact(value):
    """Keep JSON types and business quantities. Never emit credentials or unparsed form data."""
    if isinstance(value, dict):
        return {key: "***" if _private.search(str(key)) else redact(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [redact(item) for item in value]
    if isinstance(value, str) and _suspicious.search(value):
        return safe_text(value)
    return value


def visible_headers(headers):
    return {key: safe_text(value) if key.lower() in _headers else "***" for key, value in headers.items()}


def attach_json(title, data):
    try:
        allure.attach(json.dumps(data, ensure_ascii=False, default=str, indent=2), name=title,
                      attachment_type=allure.attachment_type.JSON)
    except Exception:
        logging.getLogger(__name__).warning("Could not write API evidence")


def _cell(value):
    text = str(value).replace("|", "¦").replace("\n", " ").replace("<", "‹").replace(">", "›")
    return text if len(text) <= 80 else text[:77] + "…"


@dataclass
class CaseReport:
    environment: str = ""
    phase: str = "Tayyorlov"
    comparisons: list = field(default_factory=list)
    requests: list = field(default_factory=list)
    failure: str = ""

    def description(self, original):
        lines = []
        if self.environment:
            lines.append(self.environment)
        if self.failure:
            lines.append("**To‘xtagan qadam** · " + self.failure)
        if original:
            lines.append(original)
        if self.requests:
            calls = [r for r in self.requests if r["bosqich"] == "Sinov"]
            lines.append(f"**HTTP so‘rovlar** · Sinovda {len(calls)} ta, boshqa qadamlarda "
                         f"{len(self.requests) - len(calls)} ta. So‘rov va javoblarni tegishli qadamda oching.")
        if self.comparisons:
            # Keep the header useful even for large exports and multi-step flows.
            failed = [r for r in self.comparisons if not r["mos"]]
            passed = [r for r in self.comparisons if r["mos"] and r["bosqich"] == "Sinov"]
            rows = failed + (passed or [r for r in self.comparisons if r["mos"]])[-6:]
            table = ["| Tekshiruv | Kutilgan | Haqiqiy | Natija |", "|---|---|---|---|"]
            for row in rows:
                status = "Mos" if row["mos"] else "Farq"
                table.append(f'| {_cell(row["tekshiruv"])} | {_cell(row["kutilgan"])} | '
                             f'{_cell(row["haqiqiy"])} | {status} |')
            lines.append("\n".join(table))
            lines.append("Barcha taqqoslashlar **Assertions** faylida.")
        return "\n\n".join(lines)


@contextmanager
def api_case():
    report = CaseReport()
    token = _current.set(report)
    try:
        yield report
    finally:
        _current.reset(token)


def current_case():
    return _current.get()


def record_check(title, actual, expected, matches):
    report = current_case()
    if report is None:
        return
    try:
        entry = {"bosqich": report.phase, "tekshiruv": title, "kutilgan": expected, "haqiqiy": actual,
                 "mos": bool(matches)}
        if _private.search(str(title)):
            entry["kutilgan"] = entry["haqiqiy"] = "***"
        # A long export can check thousands of identical dates and warehouse codes.
        if report.comparisons and report.comparisons[-1] == entry:
            return
        report.comparisons.append(redact(entry))
    except Exception:
        logging.getLogger(__name__).warning("Could not record API comparison")


def record_exchange(method, url, headers, body, response, error, expected_status):
    report = current_case()
    if report is None:
        return
    status = response.status_code if response is not None else None
    url = safe_url(url).split("#", 1)[0]
    path = urlsplit(url).path
    elapsed = round(response.elapsed.total_seconds() * 1000) if response is not None else None
    report.requests.append({"bosqich": report.phase, "method": method, "url": url,
                            "status": status, "ms": elapsed})
    if expected_status is not None:
        record_check("HTTP " + path.rsplit("/", 1)[-1], status, expected_status, status == expected_status)
    request = {"method": method, "url": url, "headers": visible_headers(headers), "body": redact(body)}
    reply = {"status": status, "ms": elapsed}
    if response is not None:
        reply["headers"] = visible_headers(response.headers)
        try:
            reply["body"] = redact(response.json()) if response.content else None
        except ValueError:
            reply["body"] = "JSON bo‘lmagan javob" if response.content else None
    if error is not None:
        reply["transport_error"] = type(error).__name__
    attach_json(f"Request · {method} {path}", request)
    attach_json(f"Response · {status or 'Javob yo‘q'} · {path}", reply)
