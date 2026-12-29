"""Smartup run environmenti va browser sozlamalari."""

import os
from pathlib import Path

import pytest

from scripts.runner.environment import configure_company, validate_company
from scripts.runner.run_settings import (
    apply_settings, enable_setup_flags, env_flag as read_flag, load_local_dotenv as load_credentials,
)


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
    return read_flag(os.environ, name)


def configure_environment(config):
    """Run qiymatlarini yig'adi, umumiy tekshiruvdan o'tkazadi va environmentga yuklaydi."""
    env = os.environ.copy()
    try:
        apply_settings(env)
    except (OSError, ValueError) as error:
        raise pytest.UsageError(f"Run sozlamalari xato: {error}") from None
    cli_options = {}
    if not _LOCAL_DOTENV_EXISTS:
        cli_options = {
            name.replace("-", "_"): config.getoption(f"--{name}")
            for name in ("url", "company-code", "company-password", "head-email", "head-password")
        }
    create_company = configure_company(env, cli_options)
    enable_setup_flags(
        env, headless=config.getoption("--headless"), new_code=config.getoption("--new-code"),
        disable_license_policy=config.getoption("--disable-license-policy"),
    )
    if env.get("SMARTUP_PLAN_STAGE"):
        if env["SMARTUP_PLAN_STAGE"] != env["SMARTUP_PLAN_SETUP"]:
            env["NEW_CODE"] = "0"
        env["DEFER_ALLURE_REPORT"] = "1"
    try:
        validate_company(env, cli_options)
    except ValueError as error:
        raise pytest.UsageError(str(error)) from None

    os.environ.update(env)

    return {
        "company_url": env["COMPANY_URL"],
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
