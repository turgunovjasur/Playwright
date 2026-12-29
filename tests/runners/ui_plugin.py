"""UI modullariga xos metadata va setup/group dependency qoidalari."""

import os
from pathlib import Path

import pytest

from scripts.runner.api_setup_bridge import select_setup_baseline
from tests.runners import ui_reporting
from tests.test_setup.setup_errors import SetupDependencyReadyError

ROOT = Path(__file__).resolve().parents[2]
SETUP_GROUPS = {
    "visit": ("room_id", "robot_id", "user_person_id", "currency_id_uzb", "payment_type_id"),
    "Action": ("room_id", "price_type_name_UZB"),
    "Suppliers": (),
    "BugFix": ("filial_id", "room_id", "product_id"),
    "Report": ("price_type_name_UZB",),
    "Forms": (),
}

_USER_SETUP_FAILED = False
_FAILED_UI_GROUPS = {}


def pytest_configure(config):
    global _USER_SETUP_FAILED
    _USER_SETUP_FAILED = False
    _FAILED_UI_GROUPS.clear()


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(items):
    """Collection hooklari global: metadata faqat UI itemlariga tegishli."""
    for item in items:
        if not (ui_reporting.is_user_setup(item) or ui_reporting.ui_group_name(item)):
            continue
        item._smartup_progress_context = ui_reporting.progress_metadata(item)
        item._smartup_forms_runner = ui_reporting.ui_group_name(item) == "Forms"


def pytest_collection_finish(session):
    """Restore the selected setup once before starting a configured UI module."""
    if session.config.option.collectonly or not os.environ.get("SMARTUP_PLAN_STAGE"):
        return
    groups = {ui_reporting.ui_group_name(item) for item in session.items}
    selected = groups.intersection(SETUP_GROUPS)
    if not selected:
        return
    if any(Path(item.path).is_relative_to(ROOT / "tests/test_setup") for item in session.items):
        raise pytest.UsageError("Setup va modulni alohida bajaring.")
    keys = {key for group in selected for key in SETUP_GROUPS[group]}
    try:
        select_setup_baseline(ROOT, os.environ, required_keys=keys)
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise pytest.UsageError(f"Joriy Setup ma’lumotlari yaroqsiz: {error}") from error


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    """UI setup/group dependency qoidalarini tekshiradi."""
    if ui_reporting.is_user_setup(item):
        if _USER_SETUP_FAILED:
            item._smartup_blocked_by = _USER_SETUP_FAILED
            pytest.skip(
                "Oldingi user_setup testi failed bo'lgani uchun qolgan "
                "user_setup testlari skip qilindi"
            )
        return

    group_name = ui_reporting.ui_group_name(item)
    if not group_name:
        return

    if (
        _USER_SETUP_FAILED
        and not ui_reporting.ui_group_setup_independent(item)
    ):
        item._smartup_blocked_by = _USER_SETUP_FAILED
        pytest.skip(
            "User setup failed bo'lgani uchun setupga bog'liq group test skip qilindi"
        )

    if (
        group_name in _FAILED_UI_GROUPS
        and not ui_reporting.ui_group_independent(item)
    ):
        item._smartup_blocked_by = _FAILED_UI_GROUPS[group_name]
        pytest.skip(
            f"{group_name} group ichidagi oldingi test failed bo'lgani "
            "uchun skip qilindi"
        )


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """UI setup/group failure holatini yangilaydi; reporting parent hookda."""
    global _USER_SETUP_FAILED
    outcome = yield
    report = outcome.get_result()
    if report.failed:
        if ui_reporting.is_user_setup(item) and not (
            call.excinfo and isinstance(call.excinfo.value, SetupDependencyReadyError)
        ):
            _USER_SETUP_FAILED = _USER_SETUP_FAILED or item.nodeid

        group_name = ui_reporting.ui_group_name(item)
        if (
            group_name
            and not ui_reporting.ui_group_independent(item)
        ):
            _FAILED_UI_GROUPS.setdefault(group_name, item.nodeid)


def pytest_terminal_summary(terminalreporter):
    """Forms runnerning strukturali natijalarini capture yopilgach chiqaradi."""
    reports = getattr(terminalreporter, "_smartup_forms_reports", [])
    for summary in reports:
        terminalreporter.write_sep("=", "FORMS — MARKAZIY MONITORING HISOBOTI")
        for line in summary.splitlines():
            terminalreporter.write_line(line)
