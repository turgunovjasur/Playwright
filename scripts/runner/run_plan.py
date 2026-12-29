"""One TOML plan. Each pytest family keeps its own plugins and fixture lifetime."""

import shutil
import subprocess
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from scripts.allure.allure_run_metadata import record_phase
from scripts.allure.report_lifecycle import generate_report, generate_test_summary, show_trace
from scripts.runner.api_setup_bridge import freeze_setup
from scripts.runner.run_settings import SETTINGS, SETUP_TARGETS, apply_settings, read_config
from telegram_bot.constants import MANUAL_SUITE


# Execution order is independent of the order of the TOML tables.
SECTIONS = {
    "setup": SETUP_TARGETS,
    "business": {name: name for name in ("orders", "purchases", "visit", "action", "suppliers", "reports")},
    "api": {"business": "api-business", "methods": "api-methods"},
    "forms": {"enabled": "forms"},
    "retry": {"orders": "retry-orders"},
    # Tuzatilgan xatolar testlari barcha regression testlaridan keyin ishlaydi.
    "bugfix": {"enabled": "bugfix"},
}
BUSINESS_TARGETS = ("orders", "purchases")
MODULE_REPORTS = {*BUSINESS_TARGETS, "retry-orders"}


def _check_keys(values, expected, scope, optional=()):
    if not isinstance(values, dict):
        raise ValueError(f"{scope} bo‘lim bo‘lishi kerak")
    unknown = sorted(set(values).difference(expected, optional))
    missing = sorted(expected.keys() - values.keys())
    if unknown:
        raise ValueError(f"{scope} noma’lum kalit: {', '.join(unknown)}")
    if missing:
        raise ValueError(f"{scope} kalit yetishmaydi: {', '.join(missing)}")


def load_plan(path, env=None):
    config = read_config(path)
    apply_settings(env if env is not None else {}, config)
    _check_keys(config, SECTIONS, "TOML", optional=SETTINGS)
    selected = []
    for section, targets in SECTIONS.items():
        flags = config[section]
        _check_keys(flags, targets, f"[{section}]", optional=SETTINGS.get(section, ()))
        for key, target in targets.items():
            flag = flags[key]
            if type(flag) is not int or flag not in (0, 1):
                raise ValueError(f"{section}.{key} faqat 0 yoki 1 bo‘lishi mumkin")
            if flag:
                selected.append(target)
    if sum(config["setup"][key] for key in SETUP_TARGETS) != 1:
        raise ValueError("[setup] ui va api dan faqat bittasi 1 bo‘lishi kerak")
    return selected


def validate_targets(root, plan, targets):
    """Detect missing runner files before setup creates any business data."""
    for name in plan:
        if name in BUSINESS_TARGETS:
            path = root / f"tests/test_{name}/run.py"
        else:
            if name not in targets:
                raise ValueError(f"Runner topilmadi: {name}")
            path = root / targets[name][0]
        if not path.exists():
            raise ValueError(f"Runner yo‘li topilmadi: {path.relative_to(root)}")


def _command(name, targets, results, directory):
    if name in BUSINESS_TARGETS:
        return [sys.executable, f"tests/test_{name}/run.py"]
    target, mode = targets[name]
    command = [sys.executable, "-m", "pytest", target, f"--alluredir={results}"]
    if name.startswith("api-"):
        command.extend(["-c", "tests/api/pytest.ini"])
    if name == "api-setup":
        command.append("--junitxml=test-results/api/setup-runner.xml")
    else:
        command.append(f"--junitxml={directory / (name + '.xml')}")
    if mode:
        command.append(mode)
    return command


def _merge_results(source, destination, name):
    # Keep one copy of each UUID attachment and all phase-specific diagnostics.
    for item in source.iterdir():
        if item.is_file():
            filename = f"{name}-{item.name}" if item.name.endswith("-globals.json") else item.name
            shutil.copy2(item, destination / filename)


def _run_stage(root, name, targets, env, work, directory):
    child = dict(env, SMARTUP_PLAN_STAGE=name, SMARTUP_RUNNER="1", DEFER_ALLURE_REPORT="1")
    results = work / name
    pointer = work / f"{name}.path"
    if name in MODULE_REPORTS:
        child["SMARTUP_PLAN_RESULT_FILE"] = str(pointer)
    if name == "retry-orders":
        # The direct-pytest plugin owns the recovery suite and its second attempt.
        child.pop("SMARTUP_RUNNER")
    if name == "api-setup":
        (root / "test-results/api/setup-success.json").unlink(missing_ok=True)
    command = _command(name, targets, results, directory)
    if child.get("GITHUB_ACTIONS") == "true" and child.get("TEST_TARGET") == MANUAL_SUITE:
        command = [sys.executable, "-u", "-m", "telegram_bot.telegram_progress",
                   "run", "--phase", name, "--", *command]
    code = subprocess.call(command, cwd=root, env=child)
    merged = directory / "allure-results"
    if pointer.is_file():
        results = Path(pointer.read_text(encoding="utf-8"))
        if not results.resolve().is_relative_to(root / "test-results/runs"):
            raise ValueError("Modul natijalari katalogi noto‘g‘ri")
    elif name in MODULE_REPORTS:
        code = code or 2
        record_phase(merged, name, code, problem="Modul yakuniy natijalarini yozmadi")
    if results.is_dir():
        _merge_results(results, merged, name)
    if not any(results.glob("*-result.json")):
        code = code or 2
        record_phase(merged, name, code, problem="Allure natijalari topilmadi")
    return code


def run_plan(root, plan, env, targets):
    if {"api-business", "api-methods"}.intersection(plan):
        from tests.api.core.qa_environment import qa_environment
        if qa_environment({"url": env["COMPANY_URL"], "company_code": env["COMPANY_CODE"]}) is None:
            print("API Business va Methods uchun server va QA kompaniyasi mos emas", file=sys.stderr)
            return 2
    reuse = env["NEW_CODE"] == "0"
    if reuse:
        print("Tanlangan Setup ma’lumotlari tekshiriladi. Yangi kod yaratilmaydi.", flush=True)
    else:
        print("Yangi QA kodi yaratiladi. ERP litsenziyasi yangi foydalanuvchiga o‘tishi mumkin.", flush=True)
    started = time.time()
    directory = root / "test-results/plans" / uuid4().hex
    results = directory / "allure-results"
    results.mkdir(parents=True)
    print(f"Allure: {results.relative_to(root)}", flush=True)
    child = dict(env, SMARTUP_PLAN_SETUP=plan[0], SMARTUP_PLAN_MODULES=",".join(plan[1:]))
    for key in ("ORDER_RESUME_RUN", "ORDER_RESUME_GROUP", "ORDER_RESUME_ORDER_ID", "ORDER_RETRY_PLAN",
                "SMARTUP_MODULE", "SMARTUP_MODULE_RUN_ID", "SMARTUP_PLAN_RESULT_FILE",
                "SMARTUP_PLAN_BASELINE", "SMARTUP_PLAN_DIGEST", "PYTEST_ADDOPTS"):
        child.pop(key, None)
    status = 0
    with TemporaryDirectory(dir=directory) as tmp:
        work = Path(tmp)
        for index, name in enumerate(plan, 1):
            print(f"[{index}/{len(plan)}] {name}", flush=True)
            try:
                if index == 1 and reuse:
                    freeze_setup(root, child, work)
                    print("Saqlangan Setup tasdiqlandi.", flush=True)
                    if len(plan) == 1:
                        return 0
                    continue
                code = _run_stage(root, name, targets, child, work, directory)
                if index == 1 and not code:
                    freeze_setup(root, child, work, directory / "setup.xml", started)
            except (OSError, ValueError, KeyError, TypeError) as error:
                print(f"{name}: {error}", file=sys.stderr)
                if index == 1 and reuse:
                    return 2
                record_phase(results, name, 2, problem="Setup yoki modul natijalarini tasdiqlab bo‘lmadi")
                code = 2
            status = status or code
            if (index == 1 and code) or code < 0 or code in (2, 130):
                break
    generate_test_summary(root, env, test_exit=status, command_text=" → ".join(plan),
                          started_at=started, results_dir=results, output_dir=directory)
    if env.get("DEFER_ALLURE_REPORT") != "1":
        report = generate_report(root, env, results_dir=results, open_report=env.get("OPEN_REPORT") == "1")
        status = status or report
    if env.get("SHOW_TRACE") == "1":
        show_trace(root, env)
    return status
