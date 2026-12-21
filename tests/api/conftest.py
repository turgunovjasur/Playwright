"""API-only fixtures: no page, browser, storage-state or UI runner dependency."""

import hashlib
import json
import os
import random
import re
import time
from contextlib import closing
from pathlib import Path

import allure
import pytest

from scripts.api_setup_bridge import _expected_steps, record_setup_success, validate_api_baseline
from scripts.allure_run_metadata import record_phase
from scripts.report_lifecycle import generate_report
from tests.api.core.public_client import ExternalAPI, IntegrationState, evidence
from tests.api.core.qa_environment import require_qa_environment
from tests.api.core.state import SetupState
from tests.shared import config as run_config
from utils.api_evidence import api_case, attach_json, current_case
from utils.http_reporting import business_summary_only
from utils.report_safety import safe_text


ROOT = Path(__file__).resolve().parents[2]
run_config.load_local_dotenv()

# Direct prerequisites shared by the runner and the standalone step wrappers.
# A policy skip (e.g. buying a license on smartup.online) is not a failure.
SETUP_PREREQUISITES = {
    "test_00_company": (),
    "test_01_legal_person": ("test_00_company",),
    "test_02_filial": ("test_01_legal_person",),
    "test_03_room": ("test_02_filial",),
    "test_04_robot": ("test_03_room",),
    "test_05_natural_person": ("test_02_filial",),
    "test_06_user": ("test_04_robot", "test_05_natural_person"),
    "test_07_user_attach_form": ("test_06_user",),
    "test_08_role": ("test_04_robot",),
    "test_09_role_attach_form": ("test_04_robot",),
    "test_10_buy_license": ("test_00_company",),
    "test_11_attach_license": ("test_06_user", "test_10_buy_license"),
    "test_12_change_password": ("test_06_user", "test_11_attach_license"),
    "test_13_price_type_uzb": ("test_12_change_password",),
    "test_14_price_type_usa": ("test_12_change_password",),
    "test_15_currency": ("test_12_change_password",),
    "test_16_payment_type": ("test_12_change_password",),
    "test_17_sector": ("test_12_change_password",),
    "test_18_product": ("test_17_sector", "test_13_price_type_uzb"),
    "test_19_product_usa": ("test_17_sector", "test_14_price_type_usa"),
    "test_20_natural_person_for_client_1": ("test_12_change_password",),
    "test_21_room_attachment": ("test_16_payment_type", "test_20_natural_person_for_client_1"),
    "test_22_warehouse": ("test_12_change_password",),
    "test_23_init_balance": ("test_18_product", "test_19_product_usa", "test_22_warehouse", "test_08_role"),
    "test_24_balance": ("test_23_init_balance",),
    "test_25_interorg_receiver": ("test_12_change_password",),
}


def pytest_addoption(parser):
    options = parser.getgroup("smartup-api")
    for name in ("url", "company-code", "company-password", "head-email", "head-password"):
        options.addoption("--" + name, default="")
    for name in ("headless", "new-code", "disable-license-policy"):
        options.addoption("--" + name, action="store_true", default=False)
    options.addoption("--api-data-file", default=str(ROOT / "test-results/api/data_store.json"))


def _api_suite(arg):
    """Reject ambiguous targets before setup can overwrite the regression baseline."""
    path = Path(str(arg).split("::", 1)[0]).resolve()
    root = ROOT / "tests/api"
    if path.is_relative_to(root / "business") or path.is_relative_to(root / "methods"):
        return "smartup"
    for suite in ("setup", "external", "operations"):
        if path.is_relative_to(root / suite):
            return suite
    raise pytest.UsageError("API uchun setup, business, methods, external yoki operations papkasini tanlang")


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    run_config.configure_environment(config)
    if getattr(config.option, "numprocesses", 0):
        raise pytest.UsageError("API setup is sequential; run without pytest-xdist workers")
    config.addinivalue_line("markers", "api_setup: sequential HTTP setup chain")
    config.addinivalue_line("markers", "api_external: external-service API integration")
    config.addinivalue_line("markers", "api_method: independent Smartup method test")
    config.addinivalue_line("markers", "api_operation: standalone account operation")
    suites = {_api_suite(arg) for arg in config.args}
    if len(suites) != 1:
        raise pytest.UsageError("Faqat business va methods birga ishlaydi. Setup, kurs va litsenziya alohida tanlanadi.")
    suite = suites.pop()
    config._smartup_run = suite == "smartup"
    config._api_external_run = suite in {"smartup", "external"}
    config._api_operation_run = suite == "operations"
    config._api_failures = {}
    config._api_failure_summary = ""
    config._api_default_baseline = (
        Path(config.getoption("--api-data-file")).resolve()
        == (ROOT / "test-results/api/data_store.json").resolve()
        and suite == "setup"
    )
    # IDEs may start pytest in the runner's directory. Keep default reports at the repo root.
    setup_results = ROOT / "test-results/api/allure-results"
    if not config.option.allure_report_dir:
        config.option.allure_report_dir = str(setup_results)
    if config._api_external_run or config._api_operation_run:
        report_name = "license-operation" if config._api_operation_run else "external-currency"
        if config._smartup_run:
            report_name = "smartup-integration"
        # Integration runs must never clean setup results, overwrite its JUnit,
        # or invalidate the successful baseline used by regression.
        if config.option.xmlpath and Path(config.option.xmlpath).resolve() == (ROOT / "test-results/api/setup-runner.xml").resolve():
            raise pytest.UsageError("Alohida API testi setup JUnit faylini almashtira olmaydi")
        if not config.option.collectonly and not config.option.xmlpath:
            config.option.xmlpath = str(ROOT / "test-results/api" / f"{report_name}.xml")
        if Path(config.option.allure_report_dir).resolve() == setup_results.resolve():
            config.option.allure_report_dir = str(ROOT / "test-results/api" / f"{report_name}-results")
    # Collection/custom baseline eski regression dalilini almashtirmasin.
    if not config.option.collectonly and config._api_default_baseline:
        if not config.pluginmanager.hasplugin("junitxml"):
            raise pytest.UsageError(
                "API setup tasdig‘i uchun JUnit plugini kerak; -p no:junitxml ni olib tashlang"
            )
        if not config.option.xmlpath:
            config.option.xmlpath = str(ROOT / "test-results/api/setup-runner.xml")


def pytest_sessionstart(session):
    config = session.config
    config._api_setup_started_at = time.time()
    config._api_setup_environment = dict(os.environ)
    if not config.option.collectonly and config._api_default_baseline:
        # Yangi yoki qisman setup oldingi muvaffaqiyat bilan tasdiqlanmasin.
        (ROOT / "test-results/api/setup-success.json").unlink(missing_ok=True)


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_sessionfinish(session, exitstatus):
    # JUnit pluginining sessionfinish'i faylni yozib bo‘lishini kutamiz.
    outcome = yield
    outcome.get_result()
    config = session.config
    if config.option.collectonly:
        return
    if session.exitstatus == 0 and config._api_default_baseline:
        _record_completed_setup(session)
    record_phase(config.option.allure_report_dir, "API", int(session.exitstatus),
                 problem=getattr(config, "_api_baseline_error", None))
    if config._api_external_run or config._api_operation_run:
        return

    if run_config.env_flag("SMARTUP_RUNNER"):
        return
    if (session.testscollected and run_config.env_flag("OPEN_REPORT")
            and not run_config.env_flag("DEFER_ALLURE_REPORT")):
        results = Path(config.option.allure_report_dir).resolve()
        report_dir = ROOT / "test-results/api/allure-report"
        env = os.environ.copy()
        env.setdefault("ALLURE_HISTORY_PATH", str(ROOT / "test-results/api/allure-history/history.jsonl"))
        if results.is_relative_to(report_dir.resolve()):
            print("[ALLURE] Natijalar va HTML hisobot uchun alohida kataloglar kerak.")
        else:
            report_exit = generate_report(ROOT, env, results_dir=results, report_dir=report_dir,
                                          open_report=True, background=True)
            if report_exit and not session.exitstatus:
                session.exitstatus = pytest.ExitCode.TESTS_FAILED
    # PyCharm passes --no-summary, so pytest_terminal_summary is never called.
    if config._api_failure_summary:
        terminal = config.pluginmanager.getplugin("terminalreporter")
        if terminal:
            terminal.write_sep("=", "API setup xatosi", red=True)
            terminal.write_line(config._api_failure_summary)


def _is_complete_setup(session):
    runner, expected = _expected_steps(ROOT, session.config._api_setup_environment)
    names = [item.name for item in session.items]
    return (len(names) == len(expected) and set(names) == expected
            and all(item.path.resolve() == runner for item in session.items))


def _record_completed_setup(session):
    config = session.config
    if not _is_complete_setup(session):
        return
    try:
        record_setup_success(
            ROOT, config._api_setup_environment,
            started_at=config._api_setup_started_at,
            junit_path=config.option.xmlpath,
        )
    except (OSError, ValueError, KeyError, TypeError) as error:
        session.exitstatus = pytest.ExitCode.TESTS_FAILED
        config._api_baseline_error = "API setup tasdiq fayli yozilmadi"
        terminal = config.pluginmanager.getplugin("terminalreporter")
        if terminal:
            terminal.write_line(f"API setup tasdiq fayli yozilmadi: {error}", red=True)


def _select_smartup_cases(config, items):
    """Prefer the runner for each selected scenario, retaining direct leaf selections."""
    selected = {}
    duplicates = []
    for item in items:
        scenario = getattr(item.obj, "api_scenario", item)
        key = (scenario, getattr(getattr(item, "callspec", None), "id", None))
        previous = selected.get(key)
        if previous is None:
            selected[key] = item
        elif item.path.name == "test_00_runner.py":
            duplicates.append(previous)
            selected[key] = item
        else:
            duplicates.append(item)
    if duplicates:
        items[:] = selected.values()
        config.hook.pytest_deselected(items=duplicates)


def pytest_collection_modifyitems(config, items):
    operation_items = [item for item in items if item.get_closest_marker("api_operation")]
    if operation_items:
        if not config._api_operation_run or len(operation_items) != len(items):
            raise pytest.UsageError("Litsenziya amalini alohida ishga tushiring")
        return
    external_items = [item for item in items if item.get_closest_marker("api_external")]
    if external_items and (len(external_items) != len(items) or not config._api_external_run):
        raise pytest.UsageError("Tashqi kurs integratsiyasini o‘z runnerida setupdan alohida Run qiling")
    api_items = [item for item in items if item.get_closest_marker("api_setup") or item.get_closest_marker("api_external")]
    if len(api_items) != len(items):
        raise pytest.UsageError("Run tests/api separately from the UI suites")
    if config._smartup_run:
        if len(external_items) != len(items):
            raise pytest.UsageError("Smartup API uchun api_external belgisi kerak")
        _select_smartup_cases(config, items)
        return
    # A directory selection sees both reusable leaf wrappers and the runner.
    # Keep a single execution of each step; an explicit leaf path still works.
    runner_present = any(item.path.name in {"test_0_setup_runner.py", "test_0_currency_runner.py"} for item in items)
    deselected = [item for item in items if
                  (runner_present and item.path.name not in {"test_0_setup_runner.py", "test_0_currency_runner.py"}) or
                  (os.environ["COMPANY_CODE"] != "1" and item.name == "test_00_company")]
    items[:] = [item for item in items if item not in deselected]
    if deselected:
        config.hook.pytest_deselected(items=deselected)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(item):
    with api_case():
        yield


def _report_api_case(item, call, report):
    case = current_case()
    listener = item.config.pluginmanager.getplugin("allure_listener")
    result = listener.allure_logger.get_test(None) if listener else None
    if case is None or result is None:
        return
    if report.failed and not case.failure:
        case.failure = _failure_summary(item, call, report).partition("Qadam: ")[-1].replace("\n", " · ")
    if report.when == "setup":
        case.phase = "Sinov"
    elif report.when == "call":
        case.phase = "Yakunlash"
    elif report.when == "teardown":
        if case.requests:
            attach_json("HTTP · URL, status va vaqt", case.requests)
        if case.comparisons:
            attach_json("Assertions · Kutilgan va haqiqiy", case.comparisons)
        allure.dynamic.description(case.description(result.description))


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    _report_api_case(item, call, report)
    if report.failed and item.name not in item.config._api_failures:
        item.config._api_failures[item.name] = item.nodeid
        if (not item.config._api_failure_summary and not item.config._api_external_run
                and not run_config.env_flag("SMARTUP_RUNNER")):
            item.config._api_failure_summary = _failure_summary(item, call, report)


def _failure_summary(item, call, report):
    listener = item.config.pluginmanager.getplugin("allure_listener")
    result = listener.allure_logger.get_test(None) if listener else None
    title = result.name if result and result.name else item.name
    phases = {"setup": "Testni tayyorlash", "call": "Testni bajarish", "teardown": "Testni yakunlash"}
    path = []
    steps = result.steps if result and report.when == "call" else []
    while steps:
        failed = next((step for step in reversed(steps) if step.status in {"failed", "broken"}), None)
        if failed is None:
            break
        path.append(failed.name)
        steps = failed.steps
    if call.excinfo:
        reason = str(call.excinfo.value) or call.excinfo.typename
    else:
        reason = report.longreprtext
    http_error = re.fullmatch(r"POST (\S+): HTTP (\d{3})(.*)", reason)
    if http_error:
        endpoint, status, detail = http_error.groups()
        reason = f"Server POST {endpoint} so‘roviga HTTP {status} qaytardi.{detail}"
    step = " → ".join(path) or phases[report.when]
    return f"Test: {safe_text(title)}\nQadam: {safe_text(step)}\nXato: {safe_text(reason).strip()[:800]}"


def _failed_prerequisite(step, failures):
    for prerequisite in SETUP_PREREQUISITES.get(step, ()):
        if prerequisite in failures:
            return failures[prerequisite]
        blocker = _failed_prerequisite(prerequisite, failures)
        if blocker:
            return blocker
    return None


def pytest_runtest_setup(item):
    failures = item.config._api_failures
    if not failures:
        return
    # Smartup methods and business flows each start from a fresh signed setup
    # context. Only an explicit pytest -x / --maxfail should stop other cases.
    if item.config._smartup_run:
        return
    if item.get_closest_marker("api_setup"):
        blocker = _failed_prerequisite(item.name, failures)
        if blocker:
            pytest.skip(f"Required API setup step failed: {blocker}")
    else:
        pytest.skip(f"Previous API step failed: {next(iter(failures.values()))}")


@pytest.fixture(scope="session")
def api_setup(pytestconfig, request):
    path = Path(pytestconfig.getoption("--api-data-file")).resolve()
    ui_store = (ROOT / "test-results/data/data_store.json").resolve()
    if path == ui_store:
        raise pytest.UsageError("--api-data-file must not overwrite the UI data_store.json")
    url = os.environ["COMPANY_URL"].rstrip("/")
    company = os.environ["COMPANY_CODE"]
    if run_config.env_flag("NEW_CODE") or _is_complete_setup(request.session):
        if path.exists():
            previous = path.read_bytes()
            backups = path.parent / "baseline-backups"
            backups.mkdir(parents=True, exist_ok=True)
            (backups / f"{hashlib.sha256(previous).hexdigest()}.json").write_bytes(previous)
        values = {"code": str(random.SystemRandom().randint(100000, 999999)),
                  "url": url, "company_code": company, "suite": "api_setup"}
        # The sender is new on every full setup. Retain the receiver only in its own environment.
        if path.exists():
            try:
                old_store = json.loads(previous)
            except ValueError:
                old_store = {}
            if isinstance(old_store, dict) and old_store.get("url") == url and old_store.get("company_code") == company:
                if old_store.get("receiver"):
                    values["receiver"] = old_store["receiver"]
        # Import a receiver made by the old standalone setup on its first upgrade.
        legacy = path.with_name("interorg-receiver.json")
        if "receiver" not in values and pytestconfig._api_default_baseline and legacy.is_file():
            old_receiver = json.loads(legacy.read_text(encoding="utf-8"))
            if old_receiver.get("url") == url and old_receiver.get("company_code") == company:
                values["receiver"] = old_receiver
    else:
        try:
            values = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        except (OSError, ValueError):
            raise pytest.UsageError(f"API baseline is not readable JSON: {path}") from None
        if not isinstance(values, dict):
            raise pytest.UsageError("API baseline must contain a JSON object")
        if not values or values.get("suite") != "api_setup":
            raise pytest.UsageError("API baseline missing; use NEW_CODE=1 for the complete API setup")
        if values.get("url") != url or (company != "1" and values.get("company_code") != company):
            raise pytest.UsageError("Saved API baseline belongs to a different server/company")
    state = SetupState(path, values)
    state.save()
    try:
        yield state
    finally:
        state.close()


# Business and method tests reuse the same verified setup for each case.
@pytest.fixture
def api_state(tmp_path):
    baseline = validate_api_baseline(ROOT, os.environ)
    environment = require_qa_environment(baseline)
    with business_summary_only(), closing(IntegrationState(tmp_path / "context.json", baseline)) as state:
        report = current_case()
        if report is not None:
            report.environment = f'**{environment.name}** · {state["company_code"]} · {state["filial_name"]}'
        evidence("QA", filial=state["filial_name"], user_id=state["user_id"])
        yield state


@pytest.fixture
def api(api_state):
    client = ExternalAPI(api_state)
    with closing(client.session):
        yield client


@pytest.fixture
def smartup(api_state, api):
    return api_state, api, api_state.user()
