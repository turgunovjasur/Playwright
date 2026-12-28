"""``Финансы`` navbaridagi legacy va A2 forma yo'llarini ochish UI testi.

Live inventar: ``skills/smartup-guide/references/legacy-form-navigation.md``.
Aktiv qamrov: operatsion filialda 42 direct menu forma va 67 recursive
page-link — jami 109 navigatsiya. ``Администрирование``dagi 8 direct forma va
2 child target operatsion graphda ham borligi sabab takroran tekshirilmaydi.
"""

import allure
import pytest

from tests.test_forms.monitoring.suite_runner import run_navbar_suite


pytestmark = [
    pytest.mark.ui_group("Forms", independent=True, setup_independent=True),
    allure.epic("Forms"),
    allure.feature("Navbar Forms"),
    allure.story("Финансы menu formalarini ochish"),
]

NAVBAR_TAB = "Финансы"


def run_finansy_forms(page, *, progress_test_id, terminal_reporter=None, checks=None, diagnostics=None):
    """Testcase: ``Финансы`` navbaridagi legacy va A2 formalarni tekshirish.

    1. Company admini bilan authorization qilish.
    2. ``Финансы`` markaziy forma inventorysini olish.
    3. Inventoryni filiallar bo'yicha monitoring qilib, to'liq natijani qaytarish.
    """
    return run_navbar_suite(
        page, suite_name='Forms-04 — Финансы', navbar_tab=NAVBAR_TAB, progress_test_id=progress_test_id,
        terminal_reporter=terminal_reporter, checks=checks, diagnostics=diagnostics,
    )


@allure.title("Финансы")
def test_finansy_forms(page, pytestconfig, request):
    run_finansy_forms(page, progress_test_id=request.node.name, terminal_reporter=pytestconfig.pluginmanager.get_plugin("terminalreporter"))
