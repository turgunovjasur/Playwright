"""Order va Purchase guruhlarini registr tartibida ishga tushirish.

python tests/regression/run.py
Bitta guruh uchun uning runners/test_*_runner.py faylini pytest bilan Run qiling.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import signal
import sys
import time

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from dotenv import load_dotenv
from scripts.meros_profile import configured_server, is_meros
from scripts.validate_page_navigation import main as validate_page_navigation
from scripts.report_lifecycle import generate_test_summary, _open_report
from scripts.allure_report_cli import AllureCliNotInstalled, generate_report as generate_allure_report
from tests.regression.helpers.runtime import finalize_run, new_run_id, prepare_run

from tests.regression.groups import GROUP_FEATURES, RUNNERS, SUITES, SUITE_CATEGORIES
from tests.regression.test_orders.helpers.reporting import prepare_presentation

def run_pytest(command, environment):
    """SIGINT/SIGTERMni childga uzatib, yakuniy natijani yozish uchun kutish."""
    process = subprocess.Popen(command, cwd=ROOT, env=environment)
    stopped = None
    deadline = None

    def stop(signum, _frame):
        nonlocal stopped, deadline
        if process.poll() is not None:
            return
        if stopped is None:
            stopped = signal.Signals(signum).name
            deadline = time.monotonic() + 10
            process.send_signal(signum)
        else:
            process.kill()

    previous = {sig: signal.signal(sig, stop) for sig in (signal.SIGINT, signal.SIGTERM)}
    try:
        while True:
            try:
                return process.wait(timeout=0.5), stopped
            except subprocess.TimeoutExpired:
                if deadline is not None and time.monotonic() >= deadline:
                    process.kill()
                    return process.wait(), stopped
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)


def prepare_run_report(directory):
    """Joriy run katalogini tayyorlaydi; global natijalar nusxalanmaydi."""
    results = directory / "allure-results"
    results.mkdir(exist_ok=True)
    return results


def generate_run_report(directory, results, environment):
    """Faqat shu run natijalaridan HTML; oldingi report o'zgarmaydi."""
    report = directory / "allure-report"
    report_environment = {**environment, "ALLURE_HISTORY_PATH": str(directory / "allure-history.jsonl")}
    try:
        generated = generate_allure_report(
            results, report, ROOT / "allurerc.mjs", project_root=ROOT,
            env=report_environment, clean_output=False,
        )
    except (AllureCliNotInstalled, OSError, ValueError) as error:
        print(f"[ALLURE] Joriy run reporti yaratilmadi: {error}")
        return
    if generated.returncode != 0:
        print(f"[ALLURE] Joriy run reporti yaratilmadi: exit_code={generated.returncode}")
    elif environment.get("OPEN_REPORT") == "1":
        _open_report(ROOT, report, environment, dry_run=False, background=True)


def main(*, module_suite=None):
    meros = is_meros(configured_server())
    parser = argparse.ArgumentParser(description="Tanlangan regression suite guruhlarini registr tartibida ishga tushiradi.")
    if module_suite is None:
        parser.add_argument("--suite", choices=SUITES, help="Faqat tanlangan modul. Odatiy ijroda Order va Purchase birga bajariladi.")
    else:
        parser.set_defaults(suite=module_suite)
    parser.add_argument("--resume-run", help="Tugagan original run ID: oldingi PASS tayyorlovlardan davom etish")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--group", metavar="SCN", help="Bitta guruh kodi yoki nomi, masalan SCN-001 yoki statuses")
    selection.add_argument("--from-group", metavar="SCN", help="Tanlangan guruhdan boshlab qolgan to‘liq guruhlarni ketma-ket bajarish")
    parser.add_argument("--failure-run", help="Meros: yiqilgan testning jurnalidan davom etish")
    parser.add_argument("--after-failure", action="store_true", help="Qayta tasdiqlangan xatoni qayd qilib keyingi testga o‘tish")
    parser.add_argument("--from-case", help="--from-group ichidagi mustaqil testdan davom etish")
    selection.add_argument("--category", metavar="CATEGORY", help="Suite biznes guruhidagi barcha SCNlar. Nomlar uchun --list-groups")
    selection.add_argument("--list-groups", action="store_true", help="Guruh kodlari, biznes nomlari va runner fayllari")
    parser.add_argument("--order-id", help="OL-09 davom ettiradigan saqlangan order IDsi")
    parser.add_argument("--order-retries", type=int, choices=(0, 1), default=0 if meros else 1,
                        help="Barcha Order regression testlari uchun darhol retry soni: 0 yoki 1")
    parser.add_argument("--maxfail", type=int, default=1 if meros else 0,
                        help="Yakuniy xatolar limiti; 0 — mustaqil testlarni davom ettirish")
    args = parser.parse_args()
    selected = RUNNERS if args.suite is None else SUITES[args.suite]
    if args.category is not None:
        # With no module specified, keep existing Order category commands working
        # (both modules have a payments category).
        if args.suite is None:
            args.suite = next((name for name, cats in SUITE_CATEGORIES.items() if args.category in cats), None)
            if args.suite is None:
                parser.error("Kategoriya topilmadi. Ro‘yxat uchun --list-groups ishlating.")
        categories = SUITE_CATEGORIES[args.suite]
        if args.category not in categories:
            parser.error(f"{args.suite}: --category uchun tanlang: {', '.join(categories)}")
        _, members = categories[args.category]
        selected = {group: selected[group] for group in members}
    if args.list_groups:
        if args.resume_run or args.order_id:
            parser.error("--list-groups bilan resume parametrlari berilmaydi")
        for suite in ([args.suite] if args.suite else SUITES):
            print(suite)
            scope = f"--suite {suite} " if module_suite is None else ""
            for key, (label, groups) in SUITE_CATEGORIES[suite].items():
                print(f"{label}  ({scope}--category {key})")
                for group in groups:
                    print(f"  {GROUP_FEATURES[group]}  {selected[group]}")
        return 0
    if args.after_failure and not args.failure_run:
        parser.error("--after-failure uchun --failure-run kerak")
    if args.failure_run and (args.from_case or args.resume_run or not (args.group or args.from_group)):
        parser.error("--failure-run uchun --group yoki --from-group kerak")
    if args.from_case and not args.from_group:
        parser.error("--from-case uchun --from-group kerak")
    if args.from_group is not None:
        codes = {GROUP_FEATURES[group].split(" · ", 1)[0]: group for group in selected}
        first = codes.get(args.from_group.upper(), args.from_group)
        if first not in selected:
            parser.error("--from-group uchun noma’lum guruh. --list-groups ro‘yxatini tekshiring.")
        group_names = list(selected)
        suffix = group_names[group_names.index(first):]
        selected = {group: selected[group] for group in suffix}
    if args.group is not None:
        codes = {GROUP_FEATURES[group].split(" · ", 1)[0]: group for group in selected}
        args.group = codes.get(args.group.upper(), args.group)
        if args.group not in selected:
            parser.error("Noma’lum guruh. Ro‘yxat uchun --list-groups ishlating.")
        if args.suite is None:
            args.suite = next(name for name, groups in SUITES.items() if args.group in groups)
    if args.resume_run and args.group not in {"product_limit", "bonus_limit"}:
        parser.error("--resume-run uchun product_limit yoki bonus_limit guruhini tanlang")
    if args.maxfail < 0:
        parser.error("--maxfail manfiy bo‘lishi mumkin emas")
    if bool(args.order_id) != bool(args.resume_run and args.group == "bonus_limit"):
        parser.error("--order-id faqat bonus_limit resume uchun majburiy")
    if validate_page_navigation([]):
        return 2
    load_dotenv(ROOT / ".env", override=True)
    runners = (selected[args.group],) if args.group else tuple(selected.values())
    command = [sys.executable, "-m", "pytest", *runners,
               f"--maxfail={args.maxfail}", f"--order-retries={args.order_retries}"]
    started=time.time()
    environment=os.environ.copy()
    for key in ("ORDER_RESUME_RUN", "ORDER_RESUME_GROUP", "ORDER_RESUME_ORDER_ID", "ORDER_RETRY_PLAN"):
        environment.pop(key, None)
    environment.pop("REGRESSION_FROM_CASE", None)
    environment.pop("MEROS_FAILURE_RUN", None)
    environment.pop("MEROS_AFTER_FAILURE", None)
    if args.failure_run:
        environment.update(MEROS_FAILURE_RUN=args.failure_run, MEROS_AFTER_FAILURE=str(int(args.after_failure)))
    if args.from_case:
        environment["REGRESSION_FROM_CASE"] = selected[first] + "::" + args.from_case
    if args.resume_run:
        environment.update(ORDER_RESUME_RUN=args.resume_run, ORDER_RESUME_GROUP=args.group)
    if args.order_id:
        environment["ORDER_RESUME_ORDER_ID"] = args.order_id
    environment["SMARTUP_RUNNER"]="1"
    environment["REGRESSION_SUITE"] = args.suite or "all"
    environment["REGRESSION_RUN_ID"]=new_run_id()
    directory=prepare_run(environment["REGRESSION_RUN_ID"],environment=environment)
    command.append(f"--alluredir={directory / 'allure-results'}")
    result=2
    stopped=None
    try:
        result,stopped=run_pytest(command,environment)
    finally:
        run = finalize_run(directory, result, stop_signal=stopped)
    if run["status"] == "blocked" and result == 0:
        result = 2
        run["runner_exit_code"] = result
        (directory / "run.json").write_text(
            json.dumps(run, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    from tests.regression.helpers.retry.suite import combined_results, summarize
    prepare_run_report(directory)
    results = directory / "allure-results" if args.order_id else combined_results(directory, None)
    if not args.resume_run:
        result = summarize(directory, None)
    try:
        results = prepare_presentation(results, directory / "allure-presentation-results")
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"[ALLURE] Regression taqdimoti tayyorlanmadi: {type(error).__name__}; asl natijalar ishlatiladi")
    suite_name = {None: "Order va Purchase", "orders": "Order", "purchases": "Purchase"}[args.suite]
    description = GROUP_FEATURES[args.group] if args.group else f"{suite_name} regressiyasi — barcha guruhlar"
    if args.from_group:
        description = f"{GROUP_FEATURES[first]} dan boshlab qolgan guruhlar"
    if args.category:
        description = categories[args.category][0]
    if args.resume_run:
        description += f" (davomi, manba {args.resume_run})"
    generate_test_summary(ROOT, environment, test_exit=result, command_text=description,
                          started_at=started, results_dir=results, output_dir=directory)
    if environment.get("DEFER_ALLURE_REPORT") != "1":
        generate_run_report(directory, results, environment)
    return result

if __name__=="__main__":
    raise SystemExit(main())
