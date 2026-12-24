"""Shared runtime settings for the plan, individual runners and direct pytest."""
import re
import tomllib
from pathlib import Path

from dotenv import dotenv_values


ROOT = Path(__file__).resolve().parents[2]
# [setup] combines a choice of runner with options shared by all entry points.
SETUP_TARGETS = {"ui": "setup", "api": "api-setup"}
# Keep old module-only TOML files usable. Only these keys can enter the environment.
SETTINGS = {
    "setup": {
        "new_code": ("NEW_CODE", 1),
        "disable_license_policy": ("DISABLE_LICENSE_POLICY", 0),
    },
    "execution": {"headless": ("HEADLESS", 1)},
    "report": {"open_report": ("OPEN_REPORT", 1), "show_trace": ("SHOW_TRACE", 0)},
    "ai": {
        "enabled": ("AI_ANALYSIS", 0),
        "max_cases": ("AI_MAX_CASES", 5),
        "model": ("GEMINI_MODEL", "gemini-2.5-flash-lite"),
    },
}
RUNTIME_KEYS = {key for fields in SETTINGS.values() for key, _ in fields.values()}


def read_config(path=None):
    with Path(path or ROOT / "run_config.toml").open("rb") as stream:
        return tomllib.load(stream)


def load_local_dotenv(env):
    path = ROOT / ".env"
    if not path.exists():
        return False
    # The parent has already resolved the Head profile into the verified new company.
    created = env.get("SMARTUP_PLAN_CREATED_COMPANY")
    pinned_company = (created and created == env.get("COMPANY_CODE")
                      and env.get("SMARTUP_PLAN_BASELINE") and env.get("SMARTUP_PLAN_STAGE"))
    for key, value in dotenv_values(path, interpolate=False).items():
        if pinned_company and key in {"COMPANY_CODE", "COMPANY_PASSWORD", "HEAD_ADMIN_EMAIL", "HEAD_ADMIN_PASSWORD"}:
            continue
        if value is not None and key not in RUNTIME_KEYS and not key.startswith("SMARTUP_PLAN_"):
            env[key] = value
    return True


def _validate(name, value):
    if name == "ai.model":
        if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", value):
            raise ValueError("ai.model uchun Gemini model nomini kiriting")
    elif name == "ai.max_cases":
        if type(value) is not int or value < 1:
            raise ValueError("ai.max_cases musbat butun son bo‘lishi kerak")
    elif type(value) is not int or value not in (0, 1):
        raise ValueError(f"{name} faqat 0 yoki 1 bo‘lishi mumkin")


def apply_settings(env, config=None):
    # A child inherits the resolved parent values, including custom --config and CLI overrides.
    if config is None and RUNTIME_KEYS.issubset(env):
        return
    if config is None:
        config = read_config()
    for section, fields in SETTINGS.items():
        values = config.get(section, {})
        if not isinstance(values, dict):
            raise ValueError(f"[{section}] bo‘lim bo‘lishi kerak")
        unknown = values.keys() - fields.keys()
        if section == "setup":
            unknown -= SETUP_TARGETS.keys()
        if section == "execution":
            moved = sorted(unknown.intersection(SETTINGS["setup"]))
            if moved:
                raise ValueError(f"[execution] dan [setup] ga ko‘chiring: {', '.join(moved)}")
        if unknown:
            raise ValueError(f"[{section}] noma’lum kalit: {', '.join(sorted(unknown))}")
        for field, (key, default) in fields.items():
            value = values.get(field, default)
            _validate(f"{section}.{field}", value)
            env.setdefault(key, str(value))
    if env.get("GITHUB_ACTIONS") == "true":
        env.update(HEADLESS="1", OPEN_REPORT="0", SHOW_TRACE="0")


def describe_settings(env, *, setup_target=None):
    for section, fields in SETTINGS.items():
        values = []
        if section == "setup" and setup_target is not None:
            values.extend(f"{name}={int(target == setup_target)}" for name, target in SETUP_TARGETS.items())
        values.extend(f"{field}={env[key]}" for field, (key, _) in fields.items())
        print(f"[{section}] " + "  ".join(values))


def env_flag(env, name):
    return env.get(name, "0") == "1"


def enable_setup_flags(env, *, headless, new_code, disable_license_policy):
    for enabled, key in (
        (headless, "HEADLESS"), (new_code, "NEW_CODE"), (disable_license_policy, "DISABLE_LICENSE_POLICY"),
    ):
        if enabled:
            env[key] = "1"
