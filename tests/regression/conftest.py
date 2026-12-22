"""Order va Purchase regression uchun umumiy fixture, progress va hisobotlar."""

import os
import json
import traceback
from pathlib import Path

import pytest

from tests.regression.helpers.runtime import (
    case_directory, finalize_run, order_page_context, record_phase, run_directory,
)
from tests.shared.reporting import reporting_warning
from utils.report_safety import safe_text

REGRESSION_DIR = Path(__file__).resolve().parent
_GROUP_RUNTIME = "tests.regression.helpers.group_runtime"

# Order and Purchase conftests can import helpers from this plugin before pytest_configure.
pytest.register_assert_rewrite(_GROUP_RUNTIME)


def pytest_configure(config):
    config.pluginmanager.import_plugin(_GROUP_RUNTIME)
    config.addinivalue_line("markers", "order_positive: positive A2 Order cases and explicit preparations")
    config.addinivalue_line("markers", "order_group(name): full ordered Order regression group")
    config.addinivalue_line("markers", "order_requires(*test_names): explicit earlier prerequisites in the same runner")


@pytest.fixture(scope="session")
def regression_run_dir(request):
    return run_directory(request.config)


@pytest.fixture
def regression_case_dir(request, regression_run_dir):
    return case_directory(request.node)


@pytest.fixture
def order_page(session_browser, regression_case_dir, request):
    """Positive Order uchun alohida context va aynan shu run/attempt trace'i."""
    with order_page_context(session_browser, request.node) as page:
        yield page


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(items):
    """Faqat regression itemlarini belgilaydi; umumiy reporting parent hookda."""
    for item in items:
        if not Path(str(item.path)).is_relative_to(REGRESSION_DIR):
            continue
        title = getattr(getattr(item, "obj", None), "__allure_display_name__", None)
        item._smartup_progress_context = {
            "group": "Regression",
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
            reporting_warning(item.nodeid, "Order regression dalillarini yozish", safe_text(str(error)))


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_sessionfinish(session, exitstatus):
    """Final fixturelar tugagach direct Order runi uchun alohida Allure nusxasi."""
    original_runner = os.environ.get("SMARTUP_RUNNER")
    standalone = (
        not os.environ.get("REGRESSION_RUN_ID")
        and original_runner != "1"
        and getattr(session.config, "_regression_run_dir", None) is not None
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
    directory = getattr(session.config, "_regression_run_dir", None)
    if directory is None or os.environ.get("REGRESSION_RUN_ID"):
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
                from tests.regression.test_orders.helpers.reporting import prepare_presentation
                from tests.regression.run import generate_run_report, run_pytest
                from tests.regression.helpers.retry.suite import retry_after_suite, combined_results, summarize
                # Snapshot only this session before merging the retry attempt.
                prepare_presentation(results, directory / "allure-results",
                                     started_at_ms=session.config._smartup_started_at * 1000)
                retry_directory = None
                if (not getattr(session.config, "_order_immediate_policy", False)
                        and run["status"] != "interrupted" and session.config.option.maxfail != 1):
                    environment = {**os.environ, "SMARTUP_RUNNER": "1"}
                    try:
                        retry_directory = retry_after_suite(directory, environment, run_pytest)
                    except Exception as error:
                        # A readiness/reporting error must not hide the completed
                        # first attempt or prevent its Allure report being built.
                        (directory / "retry-error.json").write_text(json.dumps({
                            "error_type": type(error).__name__,
                            "detail": safe_text(traceback.format_exc()),
                        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                        reporting_warning("Order regression", "Yagona qayta urinish", error)
                session.exitstatus = summarize(directory, retry_directory)
                presentation = prepare_presentation(
                    combined_results(directory, retry_directory), directory / "allure-presentation-results",
                )
                from scripts.allure.report_lifecycle import generate_test_summary
                from scripts.allure.allure_run_metadata import record_regression
                record_regression(presentation, directory, run, int(session.exitstatus))
                generate_test_summary(
                    REGRESSION_DIR.parents[1], dict(os.environ),
                    test_exit=int(session.exitstatus), command_text="Order regression — direct pytest",
                    started_at=session.config._smartup_started_at,
                    results_dir=presentation, output_dir=directory,
                )
                report_exit = generate_run_report(directory, presentation, dict(os.environ))
                if report_exit and not session.exitstatus:
                    session.exitstatus = pytest.ExitCode.TESTS_FAILED
            except Exception as error:
                (directory / "reporting-error.json").write_text(json.dumps({
                    "error_type": type(error).__name__,
                    "detail": safe_text(traceback.format_exc()),
                }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                reporting_warning("Order regression", "Allure taqdimotini tayyorlash", error)
