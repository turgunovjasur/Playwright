"""``Справочники`` tabidagi legacy formalarni user-visible yo'llar orqali tekshirish.

Live inventar: ``skills/smartup-guide/references/legacy-form-navigation.md``.
Aktiv qamrov — jami 88 ta navigatsiya: operatsion filialda 34 direct menu
forma, 34 page-link/sub-page-link va 14 ``Создать`` dropdown forma;
``Администрирование`` filialida 1 direct, 2 page-link va 3 ``Создать``
dropdown forma. ``Продавцы`` (7 yo'l), ``Публикация в бот`` (4 yo'l)
va ``Дашборд по MML`` (1 yo'l) — jami 12 ta yo'l umumiy skip registry
orqali qamrovdan chiqarilgan. Har bir
aktiv forma Allure va terminalda filial, tab, menu, forma, kutilgan URL va
haqiqiy URL bilan hisobot qilinadi.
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
    allure.story("Справочники menu formalarini ochish"),
]

NAVBAR_TAB = "Справочники"

# ----------------------------------------------------------------------------------------------------------------------


def run_spravochniki_forms(page, *, progress_test_id, terminal_reporter=None, checks=None, diagnostics=None):
    """Testcase: ``Справочники`` navbaridagi legacy formalarni tekshirish.

    1. Company admini bilan authorization qilish.
    2. ``Справочники`` markaziy forma inventorysini olish.
    3. Inventoryni filiallar bo'yicha monitoring qilib, to'liq natijani qaytarish.
    """
    return run_navbar_suite(
        page, suite_name='Forms-05 — Справочники', navbar_tab=NAVBAR_TAB, progress_test_id=progress_test_id,
        terminal_reporter=terminal_reporter, checks=checks, diagnostics=diagnostics,
    )


# ----------------------------------------------------------------------------------------------------------------------


@allure.title("Справочники")
def test_spravochniki_forms(page, pytestconfig, request):
    run_spravochniki_forms(page, progress_test_id=request.node.name, terminal_reporter=pytestconfig.pluginmanager.get_plugin("terminalreporter"))
