"""``Главное`` navbaridagi legacy va A2 forma yo'llarini ochish UI testi.

Live inventar: ``skills/smartup-guide/references/legacy-form-navigation.md``.
Aktiv qamrov: operatsion filialda 11 direct menu forma va 17 page-link,
``Администрирование``da esa 4 admin-only direct forma va 1 page-link — jami
33 ta navigatsiya. Admin menyusidagi qolgan 10 direct forma operatsion
filialda ham borligi sabab takroran tekshirilmaydi.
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
    allure.feature("Navbar Forms"),
    allure.story("Главное menu formalarini ochish"),
]

NAVBAR_TAB = "Главное"

# ----------------------------------------------------------------------------------------------------------------------


def run_glavnoe_forms(page, *, progress_test_id, terminal_reporter=None, checks=None, diagnostics=None):
    """Testcase: ``Главное`` navbaridagi legacy va A2 formalarni tekshirish.

    1. Company admini bilan authorization qilish.
    2. ``Главное`` markaziy forma inventorysini olish.
    3. Inventoryni filiallar bo'yicha monitoring qilib, to'liq natijani qaytarish.
    """
    return run_navbar_suite(
        page, suite_name='Forms-01 — Главное', navbar_tab=NAVBAR_TAB, progress_test_id=progress_test_id,
        terminal_reporter=terminal_reporter, checks=checks, diagnostics=diagnostics,
    )


# ----------------------------------------------------------------------------------------------------------------------


@allure.title("Главное")
def test_glavnoe_forms(page, pytestconfig, request):
    run_glavnoe_forms(
        page,
        progress_test_id=request.node.name,
        terminal_reporter=pytestconfig.pluginmanager.get_plugin("terminalreporter"),
    )
