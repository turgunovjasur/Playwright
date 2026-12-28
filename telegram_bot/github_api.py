"""GitHub Actions dispatch, monitoring, artifacts and cancellation."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import io
import json
import requests
import time
import zipfile

from .constants import (
    ACTIVE_WORKFLOW_RUN_STATUSES,
    DELIVERY_SUITE_ORDER,
    WORKFLOW_JOB_ORDER,
    TARGET_LABELS,
)
from .models import CancelRunsResult, WorkflowJob, WorkflowRun


_SUITE_EVENTS = ("schedule", "workflow_dispatch")


def _parse_run(item, *, details=False, default_status=""):
    run_id = item.get("id")
    html_url = item.get("html_url")
    if not isinstance(run_id, int) or not isinstance(html_url, str):
        return None
    if not details:
        return WorkflowRun(run_id=run_id, html_url=html_url)
    conclusion = item.get("conclusion")
    return WorkflowRun(
        run_id=run_id,
        html_url=html_url,
        status=str(item.get("status") or default_status),
        conclusion=str(conclusion) if conclusion is not None else None,
        event=str(item.get("event") or ""),
    )


class GitHubActionsClient:
    def __init__(self, token, repository, workflow, ref):
        self.repository = repository
        self.workflow = workflow
        self.ref = ref
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {token}",
                "X-GitHub-Api-Version": "2022-11-28",
            }
        )

    @property
    def workflow_url(self):
        return f"https://github.com/{self.repository}/actions/workflows/{self.workflow}"

    def dispatch(self, request, telegram_progress_message_id=None, *, telegram_reply_route=None):
        started_at = datetime.now(timezone.utc)
        url = f"https://api.github.com/repos/{self.repository}/actions/workflows/{self.workflow}/dispatches"
        inputs = {
            "suite": request.suite_key,
            "server": request.server_key,
        }
        if telegram_progress_message_id is not None:
            inputs["telegram_progress_message_id"] = str(telegram_progress_message_id)
        if telegram_reply_route:
            inputs["telegram_reply_route"] = telegram_reply_route
        response = self.session.post(
            url,
            json={
                "ref": self.ref,
                "inputs": inputs,
                "return_run_details": True,
            },
            timeout=30,
        )
        if response.status_code == 200:
            data = response.json()
            return WorkflowRun(run_id=data["workflow_run_id"], html_url=data["html_url"])
        if response.status_code != 204:
            raise RuntimeError(f"GitHub dispatch failed: {response.status_code} {response.text}")

        return self.find_new_run(started_at)

    def _get_items(self, url, key, **params):
        response = self.session.get(url, params=params, timeout=30)
        response.raise_for_status()
        return response.json().get(key, [])

    def _workflow_runs(self, *, event=None, per_page="20"):
        url = f"https://api.github.com/repos/{self.repository}/actions/workflows/{self.workflow}/runs"
        params = {"branch": self.ref}
        if event is not None:
            params["event"] = event
        return self._get_items(url, "workflow_runs", **params, per_page=per_page)

    def find_active_run(self):
        """Scheduled yoki manual workflow hozir active bo'lsa qaytaradi."""
        for item in self._workflow_runs():
            if item.get("event") not in _SUITE_EVENTS:
                continue
            if str(item.get("status", "")) in {"", "completed"}:
                continue
            run = _parse_run(item)
            if run is not None:
                return run
        return None

    def active_runs(self):
        """Repo bo'yicha barcha active workflow runlarini qaytaradi."""
        url = f"https://api.github.com/repos/{self.repository}/actions/runs"
        runs_by_id = {}
        for status in ACTIVE_WORKFLOW_RUN_STATUSES:
            page = 1
            while True:
                items = self._get_items(
                    url, "workflow_runs", status=status, per_page="100", page=str(page)
                )
                for item in items:
                    run = _parse_run(item, details=True, default_status=status)
                    if run is not None:
                        runs_by_id[run.run_id] = run
                if len(items) < 100:
                    break
                page += 1
        return sorted(runs_by_id.values(), key=lambda run: run.run_id or 0)

    def force_cancel_run(self, run_id):
        url = f"https://api.github.com/repos/{self.repository}/actions/runs/{run_id}/force-cancel"
        response = self.session.post(url, timeout=30)
        response.raise_for_status()

    def force_cancel_all_active_runs(self):
        active_runs = self.active_runs()
        cancelled_run_ids = []
        failed_run_ids = []
        for run in active_runs:
            if run.run_id is None:
                continue
            try:
                self.force_cancel_run(run.run_id)
            except requests.RequestException:
                failed_run_ids.append(run.run_id)
                continue
            cancelled_run_ids.append(run.run_id)
        return CancelRunsResult(
            active_run_ids=tuple(run.run_id for run in active_runs if run.run_id is not None),
            cancelled_run_ids=tuple(cancelled_run_ids),
            failed_run_ids=tuple(failed_run_ids),
        )

    def find_new_run(self, started_at):
        deadline = time.monotonic() + 30
        earliest = started_at - timedelta(seconds=15)
        while time.monotonic() < deadline:
            run = self.latest_matching_run(earliest)
            if run is not None:
                return run
            time.sleep(3)
        return WorkflowRun(run_id=None, html_url=self.workflow_url)

    def latest_matching_run(self, earliest):
        for item in self._workflow_runs(event="workflow_dispatch", per_page="10"):
            created_at = parse_github_time(str(item.get("created_at", "")))
            if created_at is None or created_at < earliest:
                continue
            run = _parse_run(item)
            if run is not None:
                return run
        return None

    def get_run(self, run_id):
        url = f"https://api.github.com/repos/{self.repository}/actions/runs/{run_id}"
        response = self.session.get(url, timeout=30)
        response.raise_for_status()
        return response.json()

    def get_run_status(self, run_id):
        data = self.get_run(run_id)
        return str(data.get("status", "")), data.get("conclusion"), str(data.get("html_url", self.workflow_url))

    def latest_run(self):
        for item in self._workflow_runs():
            if item.get("event") not in _SUITE_EVENTS:
                continue
            run = _parse_run(item, details=True)
            if run is not None:
                return run
        return None

    def delivery_statuses(self, run_id):
        url = f"https://api.github.com/repos/{self.repository}/actions/runs/{run_id}/artifacts"
        artifacts = self._get_items(url, "artifacts", per_page="100")
        statuses = []
        for artifact in artifacts:
            name = str(artifact.get("name") or "")
            artifact_id = artifact.get("id")
            if not name.endswith("-telegram-status") or not isinstance(artifact_id, int):
                continue
            download_url = (
                f"https://api.github.com/repos/{self.repository}/actions/"
                f"artifacts/{artifact_id}/zip"
            )
            download = self.session.get(download_url, timeout=30)
            download.raise_for_status()
            try:
                with zipfile.ZipFile(io.BytesIO(download.content)) as archive:
                    status_file = next(
                        (
                            member
                            for member in archive.namelist()
                            if member.endswith("telegram-delivery.json")
                        ),
                        None,
                    )
                    if status_file is None:
                        continue
                    data = json.loads(archive.read(status_file).decode("utf-8"))
            except (zipfile.BadZipFile, KeyError, UnicodeDecodeError, json.JSONDecodeError):
                continue
            if isinstance(data, dict):
                statuses.append(data)
        return sorted(
            statuses,
            key=lambda item: DELIVERY_SUITE_ORDER.get(
                str(item.get("suite") or ""),
                len(DELIVERY_SUITE_ORDER),
            ),
        )

    def suite_jobs(self, run_id):
        url = f"https://api.github.com/repos/{self.repository}/actions/runs/{run_id}/jobs"
        jobs = []
        for item in self._get_items(url, "jobs", per_page="100"):
            name = str(item.get("name") or "")
            suite = next(
                (
                    label
                    for label in TARGET_LABELS
                    if name == label or name.startswith(f"{label} /")
                ),
                None,
            )
            if suite is None:
                continue
            suite = TARGET_LABELS[suite]
            current_step = next(
                (
                    str(step.get("name") or "")
                    for step in (item.get("steps") or [])
                    if str(step.get("status") or "")
                    in {"in_progress", "queued", "pending"}
                ),
                "",
            )
            jobs.append(
                WorkflowJob(
                    suite=suite,
                    status=str(item.get("status") or ""),
                    conclusion=(
                        str(item.get("conclusion"))
                        if item.get("conclusion") is not None
                        else None
                    ),
                    current_step=current_step,
                )
            )
        return sorted(
            jobs,
            key=lambda item: WORKFLOW_JOB_ORDER.get(
                item.suite,
                len(WORKFLOW_JOB_ORDER),
            ),
        )


def parse_github_time(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
