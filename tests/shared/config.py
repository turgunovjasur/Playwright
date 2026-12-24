"""Smartup run environmenti va browser sozlamalari."""

import os
from pathlib import Path

import pytest

from scripts.runner.environment import CREATED_COMPANY_PASSWORD, check_requiremants
from scripts.runner.run_settings import apply_settings, load_local_dotenv as load_credentials


ROOT_DIR = Path(__file__).resolve().parents[2]
DESKTOP_WIDTH = 1920
DESKTOP_HEIGHT = 1080

_LOCAL_DOTENV_EXISTS = False


def load_local_dotenv():
    """Repo rootidagi `.env` qiymatlarini lokal pytest run uchun yuklaydi."""
    global _LOCAL_DOTENV_EXISTS
    _LOCAL_DOTENV_EXISTS = load_credentials(os.environ)


def env_flag(name):
    """1/0 environment flagida faqat `1` bo'lsa `True` qaytaradi."""
    return os.getenv(name, "0") == "1"


def option_or_env(config, option_name, *env_names):
    """Qiymatni lokal `.env`dan yoki CLI/environment manbalaridan oladi."""
    if not _LOCAL_DOTENV_EXISTS:
        value = config.getoption(option_name) or ""
        if value:
            return value
    for env_name in env_names:
        value = os.getenv(env_name, "")
        if value:
            return value
    return ""


def configure_environment(config):
    """Run qiymatlarini yig'adi, umumiy tekshiruvdan o'tkazadi va environmentga yuklaydi."""
    company_url = option_or_env(
        config,
        "--url",
        "COMPANY_URL",
        "URL",
    )
    company_code = option_or_env(config, "--company-code", "COMPANY_CODE")
    create_company = company_code == "1"

    env = os.environ.copy()
    try:
        apply_settings(env)
    except (OSError, ValueError) as error:
        raise pytest.UsageError(f"Run sozlamalari xato: {error}") from None
    env["COMPANY_URL"] = company_url
    env["COMPANY_CODE"] = company_code
    if create_company:
        env["HEAD_ADMIN_EMAIL"] = option_or_env(config, "--head-email", "HEAD_ADMIN_EMAIL")
        env["HEAD_ADMIN_PASSWORD"] = option_or_env(config, "--head-password", "HEAD_ADMIN_PASSWORD")
    else:
        env["COMPANY_PASSWORD"] = option_or_env(config, "--company-password", "COMPANY_PASSWORD")
    cli_options = {}
    if not _LOCAL_DOTENV_EXISTS:
        cli_options = {
            name.replace("-", "_"): config.getoption(f"--{name}")
            for name in ("company-password", "head-email", "head-password")
        }
    for option_name, env_name in (
        ("--headless", "HEADLESS"),
        ("--new-code", "NEW_CODE"),
        ("--disable-license-policy", "DISABLE_LICENSE_POLICY"),
    ):
        if config.getoption(option_name):
            env[env_name] = "1"
    if env.get("SMARTUP_PLAN_STAGE"):
        if env["SMARTUP_PLAN_STAGE"] != env["SMARTUP_PLAN_SETUP"]:
            env["NEW_CODE"] = "0"
        env["DEFER_ALLURE_REPORT"] = "1"
    try:
        check_requiremants(env, cli_options=cli_options)
    except ValueError as error:
        raise pytest.UsageError(str(error)) from None

    if create_company:
        env["COMPANY_PASSWORD"] = CREATED_COMPANY_PASSWORD
    os.environ.update(env)

    return {
        "company_url": company_url,
        "create_company": create_company,
    }


def browser_launch_options():
    """Chromium launch uchun Playwright optionlarini tayyorlaydi."""
    return {"headless": env_flag("HEADLESS")}


def browser_context_options():
    """Yangi browser context uchun umumiy Playwright optionlarini qaytaradi."""
    options = {
        "accept_downloads": True,
        "timezone_id": "Asia/Tashkent",
    }
    if env_flag("HEADLESS"):
        options.update(viewport={"width": DESKTOP_WIDTH, "height": DESKTOP_HEIGHT}, device_scale_factor=1)
    else:
        options["no_viewport"] = True
    return options
