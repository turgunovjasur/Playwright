"""Stable Forms identities shared by live reporting and existing-result migration."""

from __future__ import annotations

import ast
import hashlib
import json
import re
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


FORMS_FULL_NAME = "tests.test_forms.test_0_forms_runner#test_form_case"


# These historical strings are Allure hash inputs only, never import paths.
_FORMS_HISTORY_NAME = FORMS_FULL_NAME.replace("tests.", "tests.smoke.", 1)
_PREVIOUS_PACKAGES = {
    "tests.test_retry.test_orders.": "tests.regression.test_orders.verification.",
    "tests.test_setup.": "tests.smoke.test_setup.",
    "tests.test_visit.": "tests.smoke.test_groups.test_visit_grup.",
    "tests.test_reports.": "tests.smoke.test_groups.test_report_grup.",
}


def current_module_node(node):
    """Match saved manifests to the current folder layout without changing files."""
    if not isinstance(node, str):
        return node
    if node.startswith("tests/regression/test_"):
        node = node.replace("tests/regression/", "tests/", 1)
    if node.startswith("tests/test_orders/verification/"):
        return node.replace("tests/test_orders/verification/", "tests/test_retry/test_orders/", 1)
    return node


def previous_module_full_name(full_name):
    if not full_name:
        return None
    match = re.fullmatch(
        r"tests\.(test_(?:orders|purchases))\.test_\w+\.runners\.(test_\w+_runner#test_\w+)",
        full_name,
    )
    if match:
        return f"tests.regression.{match[1]}.runners.{match[2]}"
    if full_name.startswith(("tests.test_orders.", "tests.test_purchases.")):
        return full_name.replace("tests.", "tests.regression.", 1)
    for prefix, historical in _PREVIOUS_PACKAGES.items():
        if full_name.startswith(prefix):
            suffix = full_name[len(prefix):].replace("test_0_reports_runner#", "test_0_group_runner#")
            return historical + suffix
    return None


def forms_history_id(full_name, parameters):
    """Identify a navigation scenario, independently of its mutable test settings."""
    if full_name not in (FORMS_FULL_NAME, _FORMS_HISTORY_NAME):
        return None
    parameter = next((p for p in parameters if p.get("name") == "form_case"), None)
    if parameter is None:
        raise ValueError("Forms Allure result is missing its form_case parameter")
    case = ast.literal_eval(parameter["value"])
    if not isinstance(case, dict) or any(
        not case.get(key) for key in ("navbar_tab", "menu_item", "expected_path", "filial")
    ):
        raise ValueError("Forms Allure result has an incomplete navigation identity")
    # Keep separate entry paths and filial/shell coverage distinct. Display titles,
    # ordinals, readiness selectors and intermediate action waits are not identity.
    identity = {
        "version": 1,
        "fullName": _FORMS_HISTORY_NAME,
        "navbar": case["navbar_tab"],
        "column": case.get("menu_column") or None,
        "menu": case["menu_item"],
        "action": case.get("action") or None,
        "links": list(case.get("page_links") or []),
        "add_icon": bool(case.get("add_icon", False)),
        "path": case["expected_path"].strip("/"),
        "filial": case["filial"],
        "section": case.get("section"),
        "shell": case.get("shell") or "legacy",
    }
    if "page_links" not in case:
        # Older intentional-skip records retain their entry path only in label.
        # E.g. Users and Users -> Roles -> Users must remain separate scenarios.
        identity["navigation_label"] = case.get("label") or case["menu_item"]
    payload = json.dumps(identity, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _show_skip_reason(result):
    if result.get("status") != "skipped":
        return False
    message = (result.get("statusDetails") or {}).get("message") or ""
    reason = message.removeprefix("Skipped:").strip() or "Pytest skip sababini ko‘rsatmagan."
    if result.get("descriptionHtml"):
        field = "descriptionHtml"
        prefix = f"<p><strong>Skip sababi</strong></p><pre>{escape(reason)}</pre>"
    else:
        field = "description"
        prefix = "**Skip sababi**\n\n" + "\n".join("    " + line for line in reason.splitlines())
    previous = result.get(field) or ""
    if previous == prefix or previous.startswith(prefix + "\n\n"):
        return False
    result[field] = prefix + ("\n\n" + previous if previous else "")
    return True


def prepare_report_results(results_dir: Path):
    """Prepare skip descriptions and Forms identities, backing up changed records."""
    results_dir = Path(results_dir)
    changes = []
    for path in sorted(results_dir.glob("*-result.json")):
        original = path.read_bytes()
        result = json.loads(original)
        changed = _show_skip_reason(result)
        history_id = forms_history_id(result.get("fullName"), result.get("parameters", []))
        if history_id is not None and (
            result.get("historyId") != history_id
            or result.get("testCaseId") != history_id
            or any(p.get("excluded") is not True for p in result.get("parameters", []))
        ):
            result["historyId"] = history_id
            result["testCaseId"] = history_id
            # Allure 3 derives history from testCaseId + non-excluded parameters;
            # changing only the Allure 2 historyId field has no effect there.
            for parameter in result.get("parameters", []):
                parameter["excluded"] = True
            changed = True
        if changed:
            changes.append((path, original, result))
    if not changes:
        return 0, None

    backup_dir = results_dir.parent / "allure-identity-backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    backup = backup_dir / f"{results_dir.name}-{stamp}.zip"
    with ZipFile(backup, "x", compression=ZIP_DEFLATED) as archive:
        for path, original, _ in changes:
            archive.writestr(path.name, original)
    for path, _, result in changes:
        temporary = path.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
        temporary.replace(path)
    return len(changes), backup
