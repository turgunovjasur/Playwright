"""Environment access without loading files or starting services."""

from __future__ import annotations

import os


def env_value(name, default=""):
    return os.getenv(name, default).strip() or default


def telegram_paused():
    from .telegram_ci_settings import load_public_config

    return load_public_config()["paused"]


def telegram_enabled():
    return not telegram_paused() and bool(
        env_value("TELEGRAM_BOT_TOKEN") and env_value("TELEGRAM_CHAT_ID")
    )
