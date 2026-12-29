"""``Продажа`` navbaridagi user-visible forma yo'llarini ochish UI testi.

Live inventar: ``skills/smartup-guide/references/legacy-form-navigation.md``.
Aktiv qamrov: 25 direct menu forma va 13 ta rekursiv page-link — jami 38 ta
navigatsiya. ``+add`` ikonka-linklar tekshirilmaydi.
``Дашборд по продажам (БЕТА)`` va ``Коммерческий дашборд`` umumiy skip
registry orqali test rejasidan chiqariladi.
"""

import allure
import pytest

from tests.test_forms.monitoring.suite_runner import run_navbar_suite


pytestmark = [
    pytest.mark.ui_group(
        "Forms",
        independent=True,
        setup_independent=True,
    ),
    allure.epic("Forms"),
    allure.feature("Legacy Forms"),
    allure.story("Продажа menu formalarini ochish"),
]

NAVBAR_TAB = "Продажа"

# ----------------------------------------------------------------------------------------------------------------------


def run_prodaja_forms(page, *, progress_test_id, terminal_reporter=None, checks=None, diagnostics=None):
    """Testcase: ``Продажа`` navbaridagi legacy formalarni tekshirish.

    1. Company admini bilan authorization qilish.
    2. ``Продажа`` markaziy forma inventorysini olish.
    3. Inventoryni operatsion filial bo'yicha monitoring qilib, to'liq natijani qaytarish.
    """
    return run_navbar_suite(
        page, suite_name='Forms-02 — Продажа', navbar_tab=NAVBAR_TAB, progress_test_id=progress_test_id,
        terminal_reporter=terminal_reporter, checks=checks, diagnostics=diagnostics,
    )


# ----------------------------------------------------------------------------------------------------------------------


@allure.title("Продажа")
def test_prodaja_forms(page, pytestconfig, request):
    run_prodaja_forms(page, progress_test_id=request.node.name, terminal_reporter=pytestconfig.pluginmanager.get_plugin("terminalreporter"))
