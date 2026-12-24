"""Order va Purchase uchun umumiy fixture, progress va hisobotlar."""

import os
import json
import traceback
from pathlib import Path

import pytest

from tests.runners.groups import VERIFICATION_RUNNERS
from tests.runners.helpers.runtime import (
    case_directory, finalize_run, order_page_context, record_phase, run_directory,
)
from tests.shared.reporting import reporting_warning
from utils.report_safety import safe_text

ROOT = Path(__file__).resolve().parents[2]


def pytest_configure(config):
    config.addinivalue_line("markers", "order_positive: positive A2 Order cases and explicit preparations")
    config.addinivalue_line("markers", "order_group(name): full ordered Order group")
    config.addinivalue_line("markers", "order_requires(*test_names): explicit earlier prerequisites in the same runner")


@pytest.fixture(scope="session")
def module_run_dir(request):
    return run_directory(request.config)


@pytest.fixture
def module_case_dir(request, module_run_dir):
    return case_directory(request.node)


@pytest.fixture
def order_page(session_browser, module_case_dir, request):
    """Positive Order uchun alohida context va aynan shu run/attempt trace'i."""
    with order_page_context(session_browser, request.node) as page:
        yield page


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(config, items):
    """Faqat modul itemlarini belgilaydi; umumiy reporting parent hookda."""
    for item in items:
        if item.get_closest_marker("order_positive") is None:
            continue
        module = "purchases" if item.get_closest_marker("purchases") else "orders"
        marker = item.get_closest_marker("order_group")
        if marker and marker.args and marker.args[0] in VERIFICATION_RUNNERS:
            module = "retry-orders"
        config._smartup_module = module
        title = getattr(getattr(item, "obj", None), "__allure_display_name__", None)
        item._smartup_progress_context = {
            "group": module.title(),
            "runner": Path(str(item.path)).name,
            "test_id": item.name,
            "title": title or item.name,
        }


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    if item.get_closest_marker("order_positive") is not None:
        case_directory(item)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if item.get_closest_marker("order_positive") is not None:
        try:
            record_phase(item, report, call)
        except Exception as error:
            reporting_warning(item.nodeid, "Order dalillarini yozish", safe_text(str(error)))


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_sessionfinish(session, exitstatus):
    """Final fixturelar tugagach direct Order runi uchun alohida Allure nusxasi."""
    original_runner = os.environ.get("SMARTUP_RUNNER")
    standalone = (
        not os.environ.get("SMARTUP_MODULE_RUN_ID")
        and original_runner != "1"
        and getattr(session.config, "_module_run_dir", None) is not None
        and bool(session.items)
        and all(item.get_closest_marker("order_positive") for item in session.items)
        and not session.config.option.collectonly
    )
    if standalone:
        # Parent avtomatik reportni erta yaratmasin; aynan shu Order runi pastda yaratiladi.
        os.environ["SMARTUP_RUNNER"] = "1"
    try:
        outcome = yield
        outcome.get_result()
    finally:
        if standalone:
            if original_runner is None: os.environ.pop("SMARTUP_RUNNER", None)
            else: os.environ["SMARTUP_RUNNER"] = original_runner
    directory = getattr(session.config, "_module_run_dir", None)
    if directory is None or os.environ.get("SMARTUP_MODULE_RUN_ID"):
        return
    run = finalize_run(directory, int(session.exitstatus))
    if run["status"] == "blocked" and int(session.exitstatus) == 0:
        session.exitstatus = pytest.ExitCode.TESTS_FAILED
        run["runner_exit_code"] = int(session.exitstatus)
        (directory / "run.json").write_text(json.dumps(run, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if standalone:
        results = getattr(session.config.option, "allure_report_dir", None)
        if results:
            try:
                from tests.test_orders.helpers.reporting import prepare_presentation
                from tests.runners.module_cli import generate_run_report, run_pytest
                from tests.runners.helpers.retry.suite import retry_after_suite, combined_results, summarize
                # Snapshot only this session before merging the retry attempt.
                prepare_presentation(results, directory / "allure-results",
                                     started_at_ms=session.config._smartup_started_at * 1000)
                retry_directory = None
                if (not getattr(session.config, "_order_immediate_policy", False)
                        and run["status"] != "interrupted" and session.config.option.maxfail != 1):
                    environment = {**os.environ, "SMARTUP_RUNNER": "1", "SMARTUP_MODULE": run["suite"]}
                    try:
                        retry_directory = retry_after_suite(directory, environment, run_pytest)
                    except Exception as error:
                        # A readiness/reporting error must not hide the completed
                        # first attempt or prevent its Allure report being built.
                        (directory / "retry-error.json").write_text(json.dumps({
                            "error_type": type(error).__name__,
                            "detail": safe_text(traceback.format_exc()),
                        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                        reporting_warning(run["suite"], "Yagona qayta urinish", error)
                session.exitstatus = summarize(directory, retry_directory)
                presentation = prepare_presentation(
                    combined_results(directory, retry_directory), directory / "allure-presentation-results",
                )
                from scripts.allure.report_lifecycle import generate_test_summary
                from scripts.allure.allure_run_metadata import record_module
                record_module(presentation, directory, run, int(session.exitstatus))
                generate_test_summary(
                    ROOT, dict(os.environ),
                    test_exit=int(session.exitstatus), command_text=f"{run['suite']} — direct pytest",
                    started_at=session.config._smartup_started_at,
                    results_dir=presentation, output_dir=directory,
                )
                report_exit = 0
                if os.environ.get("DEFER_ALLURE_REPORT") != "1":
                    report_exit = generate_run_report(directory, presentation, dict(os.environ))
                if report_exit and not session.exitstatus:
                    session.exitstatus = pytest.ExitCode.TESTS_FAILED
            except Exception as error:
                (directory / "reporting-error.json").write_text(json.dumps({
                    "error_type": type(error).__name__,
                    "detail": safe_text(traceback.format_exc()),
                }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                reporting_warning(run["suite"], "Allure taqdimotini tayyorlash", error)
