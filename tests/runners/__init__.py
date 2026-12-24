"""Shared hooks loaded only when collecting Order or Purchase cases."""

import pytest

_GROUP_RUNTIME = "tests.runners.helpers.group_runtime"
# Child conftests import context helpers before pytest_configure runs.
pytest.register_assert_rewrite(_GROUP_RUNTIME)


def configure_business_plugins(config):
    config.pluginmanager.import_plugin("tests.runners.module_plugin")
    config.pluginmanager.import_plugin(_GROUP_RUNTIME)
