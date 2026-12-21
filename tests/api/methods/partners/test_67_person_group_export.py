"""Shaxslar guruhi / Eksport"""
import allure
import pytest

from tests.api.core.endpoints.partners import person_group_export
from tests.api.core.reporting import method_case
from tests.api.helpers.catalog import read_group, seed_person_group


pytestmark = pytest.mark.api_external


def run_person_group_export(api, api_state, qa_code):
    """1. Mijoz guruhi kod bilan topiladi."""
    with allure.step("1 · Mijoz guruhi kod bilan topiladi"):
        seed_person_group(api, api_state.user(), qa_code)
        read_group(api, person_group_export, "person", qa_code)


case = method_case(
    run_person_group_export, "Shaxslar guruhi / Eksport",
    "POS-01 · Mijoz guruhi kod bilan topiladi",
    "https://api.greenwhite.uz/#/references/persons-group-export",
)


@case
def test_67_person_group_export(api, api_state, qa_code):
    run_person_group_export(api, api_state, qa_code)
