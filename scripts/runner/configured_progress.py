"""Expose per-stage counts for configured CI plans without starting Telegram."""
import os
from pathlib import Path

from tests.shared.telegram_current_test import PhaseProgress


class ConfiguredProgress(PhaseProgress):
    def publish(self):
        try:
            super().publish()
        except OSError:
            # Progress is optional even if the runner's temp directory is unavailable.
            pass


def pytest_configure(config):
    stage = os.environ.get("SMARTUP_PLAN_STAGE")
    if stage and os.environ.get("RUNNER_TEMP"):
        path = Path(os.environ["RUNNER_TEMP"]) / f"ci-phase-{stage}.json"
        config.pluginmanager.register(ConfiguredProgress(path))
