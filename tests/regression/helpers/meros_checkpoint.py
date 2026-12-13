"""Continue a Meros group with the failed case's saved identities and prerequisite evidence."""
import os
import re

import pytest

from scripts.meros_profile import is_meros
from tests.regression.helpers.retry.planning import passed, results
from tests.regression.helpers.retry.state import day, read, write
from tests.regression.helpers.runtime import ROOT, run_directory


def restore_failure(config, items):
    run_id = os.environ.get("MEROS_FAILURE_RUN")
    if not run_id:
        return
    if not is_meros(os.environ.get("COMPANY_URL")) or not re.fullmatch(r"\d{8}T\d{6}Z-[0-9a-f]{8}", run_id):
        raise pytest.UsageError("Meros run IDsi kerak")
    source = ROOT / "test-results/runs" / run_id
    meta = read(source / "run.json")
    manifest = read(source / "retry-manifest.json")
    if (not is_meros(meta.get("server")) or meta.get("run_id") != run_id
            or not meta.get("completed_at_utc") or meta.get("status") not in {"failed", "interrupted", "blocked"}
            or manifest["day"] != day() or not manifest.get("baseline_signature")
            or meta.get("company") != os.environ.get("COMPANY_CODE")):
        raise pytest.UsageError("Manba run sanasi, kompaniyasi yoki baseline mos emas")
    found = results(source)
    failures = [i for i in items if found.get(i.nodeid, (None, {}))[1].get("status") == "failed"]
    if len(failures) != 1:
        raise pytest.UsageError("Tanlangan guruhlarda bitta qayd etilgan xato bo‘lishi kerak")
    failed = failures[0]
    start = items.index(failed)
    if any(i.nodeid in found and found[i.nodeid][1].get("status") in {"passed", "failed"}
           for i in items[start + 1:]):
        raise pytest.UsageError("Manba run xatodan keyingi testlarni allaqachon bajargan")
    evidence = found[failed.nodeid][0].parent
    snapshot = read(evidence / "retry-state.json")
    journal = read(evidence / "retry-journal.json")
    after = os.environ.get("MEROS_AFTER_FAILURE") == "1"
    if snapshot["nodeid"] != failed.nodeid or journal["nodeid"] != failed.nodeid or journal["day"] != day():
        raise pytest.UsageError("Test jurnali manbaga mos emas")
    if journal.get("retry") and not after:
        raise pytest.UsageError("Bu test qayta tekshirilgan. Davom etish uchun --after-failure ishlating.")
    group = failed.get_closest_marker("order_group").args[0]
    prefix = [i for i in items[:start] if i.get_closest_marker("order_group").args[0] == group]
    carried = read(source / "meros-prefix.json") if (source / "meros-prefix.json").exists() else {}
    previous = {s["nodeid"]: s["requires"] for s in manifest["cases"]}
    for item in [*prefix, failed]:
        if item.nodeid in previous and previous[item.nodeid] != list(item._order_required_steps):
            raise pytest.UsageError("Manba run va joriy bog‘lanishlar farq qiladi")
    proofs = {}
    for item in prefix:
        node = item.nodeid
        if node in found and passed(found[node][1]):
            prior = read(found[node][0].parent / "retry-journal.json")
            proofs[node] = {k: {**v, "entity_id": prior["operations"].get(k, {}).get("entity_id")}
                            for k, v in prior.get("contracts", {}).items()}
        elif node in carried:
            proofs[node] = carried[node]
    config._order_passed.update(proofs)
    config._order_preparation_contracts = proofs.copy()
    config._retry_states = {group: snapshot["before"]}
    config._meros_baseline = manifest["baseline_signature"]
    target = run_directory(config)
    write(target / "meros-prefix.json", proofs)
    if (source / "preparations.json").exists():
        write(target / "preparations.json", read(source / "preparations.json"))
    if not after:
        failed._order_inline_source = journal
    cut = start + int(after)
    excluded = items[:cut]
    del items[:cut]
    config.hook.pytest_deselected(items=excluded)
    write(target / "meros-continuation.json", {"source_run": run_id, "failed": failed.nodeid, "after": after})
