from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))

from scripts.allure.allure_run_metadata import record_phase
from scripts.allure.report_lifecycle import generate_report, generate_test_summary, show_trace
from scripts.runner.api_setup_bridge import validate_api_baseline
from scripts.runner.environment import CREATED_COMPANY_PASSWORD, check_requiremants
from scripts.runner.run_plan import BUSINESS_TARGETS, load_plan, run_plan, validate_targets
from scripts.validation.validate_page_navigation import validate_runner_navigation
from tests.test_orders.groups import VERIFICATION_RUNNERS


TARGETS = {
    "api-setup": ("tests/api/setup/test_0_setup_runner.py", "--new-code"),
    "api-business": ("tests/api/business/test_00_runner.py", ""),
    "api-methods": ("tests/api/methods/test_00_runner.py", ""),
    "setup": ("tests/test_setup/test_0_setup_runner.py", "--new-code"),
    "company": ("tests/test_setup/test_0_setup_runner.py::test_00_company", "--new-code"),
    "visit": ("tests/test_visit/test_0_visit_runner.py", ""),
    "reports": ("tests/test_reports/test_0_reports_runner.py", ""),
    "forms": ("tests/test_forms/test_0_forms_runner.py", ""),
    "action": ("tests/test_action", ""),
    "suppliers": ("tests/test_suppliers", ""),
    "retry-orders": (VERIFICATION_RUNNERS["recovery"], ""),
}


def env_flag(env, name):
    """1/0 environment flagida faqat `1` bo'lsa `True` qaytaradi."""
    return env.get(name, "0") == "1"


def load_local_dotenv(env):
    env_path = ROOT / ".env"
    if not env_path.exists():
        return False
    values = dotenv_values(env_path, interpolate=False)
    env.update({key: value for key, value in values.items() if value is not None})
    return True


def command_text(command):
    masked = []
    hide_next = False
    for item in command:
        if hide_next:
            masked.append("***")
            hide_next = False
            continue
        masked.append(item)
        if item in {"--company-password", "--head-password"}:
            hide_next = True
    return " ".join(masked)


def run(command, env, dry_run=False):
    print(command_text(command), flush=True)
    if dry_run:
        return 0
    return subprocess.call(command, cwd=ROOT, env=env)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Smartup testlarini Mac, Linux va Windows terminalida ishga tushiradi."
    )
    parser.add_argument(
        "target",
        nargs="?",
        help="Standart: run_config.toml. Alohida modul (" + ", ".join((*TARGETS, *BUSINESS_TARGETS)) + ") yoki pytest fayli va node ID.",
    )
    parser.add_argument("--config", type=Path, help="Boshqa TOML reja fayli (target bilan ishlatilmaydi).")
    parser.add_argument("--url", help="Server URL; lokal .env bo'lsa COMPANY_URL ishlatiladi.")
    parser.add_argument("--company-code", help="Majburiy: 1 — yangi company yaratish; boshqa kod — mavjud company.")
    parser.add_argument("--company-password", help="Mavjud company admin paroli; company code 1 bo'lmasa majburiy.")
    parser.add_argument("--head-email", help="--company-code 1 bilan head profil emaili.")
    parser.add_argument("--head-password", help="--company-code 1 bilan head profil paroli.")
    parser.add_argument("--headless", action="store_true", help="Chromium headless rejimda ishlaydi.")
    parser.add_argument(
        "--disable-license-policy",
        action="store_true",
        help="--company-code 1 bilan company Security tabidagi 'Политика лицензирования'ni o'chiradi.",
    )
    parser.add_argument("--open-report", action="store_true", help="Allure reportni generate qilib ochadi.")
    parser.add_argument(
        "--clean-results",
        "--new-report",
        dest="clean_results",
        action="store_true",
        help="Yangi toza Allure report boshlaydi; --clean-results eski alias sifatida ishlaydi.",
    )
    parser.add_argument("--show-trace", action="store_true", help="Oxirgi Playwright trace viewerini ochadi.")
    parser.add_argument("--dry-run", action="store_true", help="Commandni ko'rsatadi, lekin ishga tushirmaydi.")
    return parser.parse_known_args()


def main():
    args, pytest_extra = parse_args()
    if args.config is not None and args.target is not None:
        print("--config bilan alohida target berilmaydi", file=sys.stderr)
        return 2
    plan = None
    if args.target is None:
        if pytest_extra:
            print("TOML rejaga qo‘shimcha pytest parametrlari berilmaydi", file=sys.stderr)
            return 2
        try:
            plan = load_plan(args.config or ROOT / "run_config.toml")
            validate_targets(ROOT, plan, TARGETS)
        except (OSError, ValueError) as error:
            print(f"Run rejasi xato: {error}", file=sys.stderr)
            return 2
        print("Run tartibi: " + " → ".join("ui-setup" if name == "setup" else name for name in plan), flush=True)
        if args.dry_run:
            return 0
    business = args.target in BUSINESS_TARGETS
    if business:
        command = [sys.executable, f"tests/test_{args.target}/run.py", *pytest_extra]
        if args.dry_run or "--list-groups" in pytest_extra or any(
            x == "--locate" or x.startswith("--locate=") for x in pytest_extra
        ):
            return run(command, os.environ.copy(), dry_run=args.dry_run)
    elif not plan and args.target not in TARGETS:
        file = Path(args.target.split("::", 1)[0])
        if file.suffix != ".py" or not file.is_file():
            print(f"Noma’lum modul yoki test fayli: {args.target}", file=sys.stderr)
            return 2
    if not business and validate_runner_navigation():
        return 2
    env = os.environ.copy()
    local_dotenv_exists = load_local_dotenv(env)

    unsupported_ai_flags = [
        item
        for item in pytest_extra
        if item in {"--ai-summary", "--no-ai-summary"}
        or item.startswith("--ai-model")
    ]
    if unsupported_ai_flags:
        print(
            "AI tahlili AI_ANALYSIS=1/0 bilan boshqariladi; yoqish uchun GEMINI_API_KEY kerak. "
            "AI_MAX_CASES (default 5) va GEMINI_MODEL orqali limit/model tanlanadi.",
            file=sys.stderr,
        )
        return 2

    environment_url = env.get("COMPANY_URL") or env.get("URL") or ""
    if local_dotenv_exists:
        company_url_arg = environment_url
        company_code = env.get("COMPANY_CODE", "")
        disable_license_policy = env_flag(env, "DISABLE_LICENSE_POLICY")
    else:
        company_url_arg = args.url or environment_url
        company_code = args.company_code or env.get("COMPANY_CODE") or ""
        disable_license_policy = args.disable_license_policy or env_flag(env, "DISABLE_LICENSE_POLICY")

    create_company = company_code == "1"
    env["COMPANY_CODE"] = company_code

    env["SMARTUP_RUNNER"] = "1"
    env["COMPANY_URL"] = company_url_arg
    if args.clean_results:
        env["CLEAN_ALLURE_RESULTS"] = "1"
    if create_company and (plan or business or (args.target in TARGETS and not TARGETS[args.target][1])):
        print("Bu modulga mavjud kompaniya kodi kerak", file=sys.stderr)
        return 2
    if args.target == "company" and not create_company:
        print("company target faqat COMPANY_CODE=1 bilan ishlaydi", file=sys.stderr)
        return 2

    if create_company:
        head_email = (
            env.get("HEAD_ADMIN_EMAIL", "")
            if local_dotenv_exists
            else (args.head_email or env.get("HEAD_ADMIN_EMAIL") or "")
        )
        head_password = (
            env.get("HEAD_ADMIN_PASSWORD", "")
            if local_dotenv_exists
            else (args.head_password or env.get("HEAD_ADMIN_PASSWORD") or "")
        )
        env["HEAD_ADMIN_EMAIL"] = head_email
        env["HEAD_ADMIN_PASSWORD"] = head_password
    else:
        if local_dotenv_exists:
            company_password = env.get("COMPANY_PASSWORD", "")
        else:
            company_password = args.company_password or env.get("COMPANY_PASSWORD") or ""
        env["COMPANY_PASSWORD"] = company_password

    if not local_dotenv_exists:
        for enabled, name in (
            (args.headless, "HEADLESS"),
            ("--new-code" in pytest_extra, "NEW_CODE"),
            (args.disable_license_policy, "DISABLE_LICENSE_POLICY"),
        ):
            if enabled:
                env[name] = "1"
    if args.open_report:
        env["OPEN_REPORT"] = "1"
    if args.show_trace:
        env["SHOW_TRACE"] = "1"
    try:
        check_requiremants(env, cli_options={} if local_dotenv_exists else vars(args))
    except ValueError as error:
        print(str(error), file=sys.stderr)
        return 2
    if create_company:
        env["COMPANY_PASSWORD"] = CREATED_COMPANY_PASSWORD

    if plan:
        return run_plan(ROOT, plan, env, TARGETS)
    if business:
        return run(command, env)

    target, code_mode = TARGETS.get(args.target, (args.target, ""))
    pytest_command = [sys.executable, "-m", "pytest", target]
    if args.target.startswith("api-"):
        pytest_command.extend(["-c", "tests/api/pytest.ini"])
    if args.target == "api-setup":
        pytest_command.append("--junitxml=test-results/api/setup-runner.xml")
        if not args.dry_run:
            # Oldingi muvaffaqiyat yangi, qisman runni yashirmasligi kerak.
            (ROOT / "test-results/api/setup-success.json").unlink(missing_ok=True)

    if code_mode:
        pytest_command.append(code_mode)
    headless = env_flag(env, "HEADLESS")
    if not local_dotenv_exists:
        headless = headless or args.headless
    if headless:
        pytest_command.append("--headless")
    pytest_command.extend(["--url", company_url_arg])
    pytest_command.extend(["--company-code", company_code])
    if create_company:
        pytest_command.extend(["--head-email", env["HEAD_ADMIN_EMAIL"]])
        pytest_command.extend(["--head-password", env["HEAD_ADMIN_PASSWORD"]])
    else:
        pytest_command.extend(["--company-password", env["COMPANY_PASSWORD"]])
    if disable_license_policy:
        pytest_command.append("--disable-license-policy")
    pytest_command.extend(pytest_extra)

    if create_company:
        print(f"Company setup: enabled by COMPANY_CODE=1 ({company_url_arg})")
        if disable_license_policy:
            print("Company license policy: will be disabled")
    else:
        print(f"Company setup: skipped; using company_code={env['COMPANY_CODE']}")

    if (ROOT / target).resolve() == (ROOT / VERIFICATION_RUNNERS["recovery"]).resolve():
        # The standalone pytest plugin owns the second pass and the combined report.
        for key in ("SMARTUP_RUNNER", "SMARTUP_MODULE_RUN_ID", "ORDER_RETRY_PLAN",
                    "ORDER_RESUME_RUN", "ORDER_RESUME_GROUP", "ORDER_RESUME_ORDER_ID"):
            env.pop(key, None)
        return run(pytest_command, env, dry_run=args.dry_run)

    run_started_at = time.time()
    test_exit = run(pytest_command, env, dry_run=args.dry_run)

    if args.target.startswith("api-"):
        setup = args.target == "api-setup"
        results = ROOT / "test-results/api" / ("allure-results" if setup else "smartup-integration-results")
        if setup and test_exit == 0 and not args.dry_run:
            try:
                validate_api_baseline(ROOT, env)
            except (OSError, ValueError, KeyError, TypeError) as error:
                print(f"API setup baseline tasdiqlanmadi: {error}", file=sys.stderr)
                test_exit = 2
                record_phase(results, "API", test_exit, problem="API setup bazasi tasdiqlanmadi")
        print(f"API natijalari: {results.relative_to(ROOT)}")
        if not env_flag(env, "DEFER_ALLURE_REPORT"):
            env.setdefault("ALLURE_HISTORY_PATH", str(ROOT / "test-results/api/allure-history/history.jsonl"))
            report_exit = generate_report(ROOT, env, results_dir=results,
                                          report_dir="test-results/api/allure-report",
                                          open_report=env_flag(env, "OPEN_REPORT"), dry_run=args.dry_run)
            return test_exit or report_exit
        return test_exit

    generate_test_summary(
        ROOT,
        env,
        test_exit=test_exit,
        command_text=command_text(pytest_command),
        started_at=run_started_at,
        dry_run=args.dry_run,
    )

    if not env_flag(env, "DEFER_ALLURE_REPORT"):
        report_exit = generate_report(
            ROOT,
            env,
            open_report=args.open_report or env_flag(env, "OPEN_REPORT"),
            dry_run=args.dry_run,
        )
        test_exit = test_exit or report_exit
    if args.show_trace or env_flag(env, "SHOW_TRACE"):
        show_trace(ROOT, env, dry_run=args.dry_run)

    return test_exit


if __name__ == "__main__":
    raise SystemExit(main())
