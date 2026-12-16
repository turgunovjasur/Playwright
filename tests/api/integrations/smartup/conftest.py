"""One immutable setup snapshot, isolated HTTP clients and an on-demand headless web check."""
from contextlib import ExitStack
from pathlib import Path
import os

import pytest
from playwright.sync_api import sync_playwright

from scripts.api_setup_bridge import validate_api_baseline
from tests.api.state import SetupState
from tests.regression.test_orders.helpers.group_auth import GroupLogin
from utils.http_reporting import business_summary_only

from .client import ExternalAPI, evidence


@pytest.fixture
def smartup(tmp_path):
    root = Path(__file__).resolve().parents[4]
    baseline = validate_api_baseline(root, os.environ)
    with business_summary_only(), ExitStack() as stack:
        state = SetupState(tmp_path / "context.json", baseline)
        stack.callback(state.close)
        external = ExternalAPI(state)
        stack.callback(external.session.close)
        web = state.user()
        evidence("QA", filial=state["filial_name"], user_id=state["user_id"])
        yield state, external, web


@pytest.fixture
def open_web(smartup, tmp_path):
    state, _, _ = smartup
    with ExitStack() as stack:
        def launch():
            pw = stack.enter_context(sync_playwright())
            browser = pw.chromium.launch(headless=True)
            stack.callback(browser.close)
            context = browser.new_context(locale="ru-RU", viewport={"width": 1680, "height": 980})
            stack.callback(context.close)
            page = context.new_page()
            GroupLogin(state.values).prepare_page(page, state.values, tmp_path)
            return page
        yield launch
