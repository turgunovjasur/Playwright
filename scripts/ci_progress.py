"""Publish a public, count-only GitHub Check from the Ubuntu CI runner.

The background process only reads progress files. The final workflow step
serializes with any pending update so it cannot be overwritten by a heartbeat.
"""
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import sys
import time
from urllib.request import Request, urlopen

from telegram_bot.constants import TARGET_LABELS
from telegram_bot.metrics import _result_metrics, phase_counts
from telegram_bot.paths import STATE_FILE

INTERVAL = 60
MODULES = set(TARGET_LABELS) | {"configured", "api-business", "api-methods", "retry-orders"}


def read_state(path):
    # The Telegram writer may be rewriting the file at this exact instant.
    for attempt in range(3):
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return {}
        except json.JSONDecodeError:
            if attempt == 2:
                raise
            time.sleep(0.05)


def snapshot(suite, temp):
    if suite == "configured":
        files = sorted(temp.glob("ci-phase-*.json"), key=lambda p: p.stat().st_mtime_ns)
        current = files[-1].stem.removeprefix("ci-phase-") if files else None
        return current, phase_counts(read_state(p) for p in files)

    state = read_state(STATE_FILE)
    phases = state.get("phases")
    if phases:
        current = next((name for name, row in phases.items() if row["outcome"] == "running"), None)
        return ("api-setup" if current == "API setup" else current), phase_counts(phases.values())

    metrics = _result_metrics(state)
    return (suite if state.get("test_started_epoch") else None), {
        "total": max(state.get("current_test_total", 0), metrics["total"]),
        "passed": metrics["passed"], "failed": metrics["failed_total"], "skipped": metrics["skipped"],
    }


def payload(temp, conclusion):
    env = os.environ
    suite, server = env["TEST_TARGET"], env["TEST_SERVER_KEY"]
    if suite not in MODULES or server not in {"smartup", "app3"}:
        raise ValueError("Unknown CI target")
    current, counts = snapshot(suite, temp)
    # Never publish test titles, failure text, identities, or Telegram state.
    if any(type(n) is not int or n < 0 for n in counts.values()):
        raise ValueError("Invalid counters")
    completed = counts["passed"] + counts["failed"] + counts["skipped"]
    total = max(completed, counts["total"])
    # Configured plans discover the next stage's tests only when it starts.
    known = total > 0 and (suite != "configured" or conclusion == "success")
    status = "completed" if conclusion else "in_progress"
    data = {
        "run_id": int(env["GITHUB_RUN_ID"]), "run_attempt": int(env["GITHUB_RUN_ATTEMPT"]),
        "status": status, "conclusion": conclusion, "suite": suite, "server": server,
        "current_module": current if not conclusion and current in MODULES else None,
        **counts, "completed": completed, "total": total if known else None,
        "progress": completed * 100 // total if known else None,
        "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    output = {"title": f"{suite} · {completed}/{data['total'] or '?'} · {conclusion or 'in progress'}",
              "summary": json.dumps(data, separators=(",", ":"))}
    body = {"status": status, "output": output}
    if conclusion:
        body["conclusion"] = conclusion
    return body


def api(method, path, body=None):
    url = f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/{path}"
    request = Request(url, method=method, headers={
        "Authorization": "Bearer " + os.environ["GH_TOKEN"],
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
        "X-GitHub-Api-Version": "2026-03-10",
    }, data=json.dumps(body).encode() if body is not None else None)
    with urlopen(request, timeout=5) as response:
        return json.load(response)


def publish(temp, key, conclusion):
    id_file = temp / (key + ".id")
    body = payload(temp, conclusion)
    if id_file.exists():
        check_id = int(id_file.read_text())
    else:
        sha = os.environ["GITHUB_SHA"]
        # Recover an accepted POST whose response timed out, without creating duplicates.
        existing = api("GET", f"commits/{sha}/check-runs?check_name={key}&filter=all")
        check_id = next((c["id"] for c in existing["check_runs"]
                         if c["external_id"] == key and c["app"]["slug"] == "github-actions"), None)
        if not check_id:
            check = api("POST", "check-runs", {
                "name": key, "external_id": key, "head_sha": sha, **body,
            })
            id_file.write_text(str(check["id"]))
            return
        id_file.write_text(str(check_id))
    api("PATCH", f"check-runs/{check_id}", body)


def main(mode):
    if mode not in {"watch", "finish"}:
        raise ValueError("Expected watch or finish")
    temp = Path(os.environ["RUNNER_TEMP"])
    key = f"playwright-progress-{os.environ['GITHUB_RUN_ID']}-{os.environ['GITHUB_RUN_ATTEMPT']}"
    done = temp / (key + ".done")
    conclusion = os.environ["JOB_STATUS"] if mode == "finish" else None
    while True:
        started = time.monotonic()
        with (temp / (key + ".lock")).open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if done.exists():
                return
            if conclusion:
                done.touch()
            for attempt in range(2 if conclusion else 1):
                if attempt:
                    time.sleep(1)
                try:
                    publish(temp, key, conclusion)
                    break
                except Exception as exc:
                    # Do not log response bodies or let reporting change the job outcome.
                    print(f"::warning::GitHub progress unavailable ({type(exc).__name__}, "
                          f"HTTP {getattr(exc, 'code', '-')})")
            if conclusion:
                return
        time.sleep(max(1, INTERVAL - (time.monotonic() - started)))


if __name__ == "__main__":
    main(sys.argv[1])
