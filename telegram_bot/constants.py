"""Shared display labels and explicit bot/CI delivery policies."""

from __future__ import annotations

from datetime import timedelta, timezone

STATUS_POLL_INTERVAL_SECONDS = 30

STATUS_POLL_ERROR_LIMIT = 5

TELEGRAM_REQUEST_ATTEMPTS = 3

TELEGRAM_RETRY_DELAYS_SECONDS = (2, 5, 10)

TELEGRAM_MAX_RETRY_WAIT_SECONDS = 10

TASHKENT_TZ = timezone(timedelta(hours=5))

MANUAL_SUITE = "ui-regression"
TARGET_LABELS = {
    MANUAL_SUITE: "UI Setup + Regression",
    "api-setup": "API setup",
    "setup": "UI setup",
    "visit": "Visit",
    "reports": "Reports",
    "action": "Action",
    "suppliers": "Suppliers",
    "bugfix": "Bug fixes",
    "orders": "Orders",
    "purchases": "Purchases",
}

BUSINESS_TARGETS = {"orders", "purchases"}
UI_TARGETS = TARGET_LABELS.keys() - BUSINESS_TARGETS - {"api-setup", MANUAL_SUITE}
WORKFLOW_JOB_ORDER = {label: index for index, label in enumerate(TARGET_LABELS.values())}
DELIVERY_SUITE_ORDER = WORKFLOW_JOB_ORDER

ACTIVE_WORKFLOW_RUN_STATUSES = (
    "queued",
    "in_progress",
    "waiting",
    "requested",
    "pending",
)

EVENT_PREFIX = "SMARTUP_PROGRESS "

MAX_MESSAGE_LENGTH = 3900

OPERATIONAL_FILIAL_PLACEHOLDER = "<operatsion filial>"

PROGRESS_EDIT_INTERVAL_SECONDS = 10

FINAL_DELIVERY_ATTEMPTS = TELEGRAM_REQUEST_ATTEMPTS

FINAL_RETRY_WAIT_BUDGET_SECONDS = TELEGRAM_MAX_RETRY_WAIT_SECONDS

AI_CONFIDENCE_LABELS = {
    "low": "past",
    "medium": "o‘rta",
    "high": "yuqori",
}
