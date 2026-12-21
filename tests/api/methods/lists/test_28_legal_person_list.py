"""Yuridik shaxs / Ro'yxat"""
import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints.lists import legal_person_list
from tests.api.core.public_client import check
from tests.api.core.reporting import method_case
from tests.api.helpers.checks import selected_row


pytestmark = pytest.mark.api_external


def run_legal_person_list(api, api_state):
    """1. Yuridik shaxs ID bo‘yicha yagona faol qator qaytadi."""
    with allure.step("1 · Yuridik shaxs ID bo‘yicha yagona faol qator qaytadi"):
        row = selected_row(api, legal_person_list, "person_id", api_state["legal_person_id"])
        require_fields(row, state="A")
        check("Nomi mavjud", bool(row["name"]), True)


case = method_case(
    run_legal_person_list, "Yuridik shaxs / Ro'yxat",
    "POS-01 · Yuridik shaxs ID bo‘yicha yagona faol qator qaytadi",
    "https://api.greenwhite.uz/#/api-v2-list/legal-person-list",
)


@case
def test_28_legal_person_list(api, api_state):
    run_legal_person_list(api, api_state)
