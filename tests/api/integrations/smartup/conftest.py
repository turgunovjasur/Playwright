"""Reuse signed setup data. Only scenarios that seed data need an internal API client."""
from contextlib import closing
import os
from pathlib import Path

import pytest

from scripts.api_setup_bridge import validate_api_baseline
from tests.api.qa_environment import require_qa_environment
from tests.api.state import SetupState
from utils.api_evidence import current_case
from utils.http_reporting import business_summary_only

from .client import ExternalAPI, evidence


@pytest.fixture
def api_state(tmp_path):
    root = Path(__file__).resolve().parents[4]
    baseline = validate_api_baseline(root, os.environ)
    environment = require_qa_environment(baseline)
    with business_summary_only(), closing(SetupState(tmp_path / "context.json", baseline)) as state:
        report = current_case()
        if report is not None:
            report.environment = f'**{environment.name}** · {state["company_code"]} · {state["filial_name"]}'
        evidence("QA", filial=state["filial_name"], user_id=state["user_id"])
        yield state


@pytest.fixture
def api(api_state):
    client = ExternalAPI(api_state)
    with closing(client.session):
        yield client


@pytest.fixture
def smartup(api_state, api):
    return api_state, api, api_state.user()
