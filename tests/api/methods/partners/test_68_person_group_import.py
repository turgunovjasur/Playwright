"""Shaxslar guruhi / Import"""
import allure
import pytest

from tests.api.core import pending
from tests.api.core.endpoints import partners
from tests.api.core.endpoints.partners import person_group_import
from tests.api.core.reporting import method_case
from tests.api.helpers.catalog import read_group, save_group


pytestmark = pytest.mark.api_external


def run_person_group_import(api, qa_code):
    """1. Mijoz guruhi ichki turi bilan saqlanadi."""
    with allure.step("1 · Mijoz guruhi ichki turi bilan saqlanadi"):
        save_group(api, person_group_import, "person", qa_code)
        read_group(api, partners.person_group_export, "person", qa_code)


case = method_case(
    run_person_group_import, "Shaxslar guruhi / Import",
    "POS-01 · Mijoz guruhi ichki turi bilan saqlanadi",
    "https://api.greenwhite.uz/#/references/persons-group-import",
    pending.new_person_group,
)


@case
def test_68_person_group_import(api, qa_code):
    run_person_group_import(api, qa_code)
