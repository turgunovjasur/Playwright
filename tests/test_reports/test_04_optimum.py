
import allure
import pytest

from tests.test_reports.flow_report.report_helpers import start_admin_report
from tests.test_reports.flow_report.report_helpers import generate_and_verify_download, open_report

pytestmark = [
    pytest.mark.ui_group("Report", independent=True),
    allure.epic("Report Group"),
    allure.feature("Integration Report"),
    allure.story("Optimum"),
]


# ----------------------------------------------------------------------------------------------------------------------

def run_report_optimum_check(page):
    """Testcase: Optimum periodi, integration sozlamalari va ZIP downloadini tekshirish.

    1. Birinchi operatsion filialda Optimum reportini ochib period defaultlarini tekshirish.
    2. Product group va sakkizta operation prefiksini real label orqali sozlash.
    3. Sozlamani saqlab main formaga qaytishni tekshirish.
    4. Optimum ZIP download nomi va fayl bo'sh emasligini tekshirish.
    """
    base, run_suffix, month_start = start_admin_report(page)

    with allure.step("1 - Optimum reporti va period defaultlarini tekshirish"):
        open_report(base, "optimum", "Интеграция OPTIMUM")
        base.date_picker(label="Дата начала", date=month_start)
        base.date_picker(label="Конец периода", date="today")
        base.text("Выбранный период не должен превышать 3 месяца")

    with allure.step("2 - Product group va sakkizta operation prefiksini sozlash"):
        base.click(name="Настройки", exact=True)
        base.b_input(label="Продуктовое группа", value="Группа", clear=True)
        base.checkbox(label="Подтипы характеристик", expect_checked=True)
        prefixes = (
            ('Префикс для "Перемещение между складами (отгрузка)"', "1"),
            ('Префикс для "Перемещение между складами (приход)"', "2"),
            ('Префикс для "Инвентаризации: списание со склада"', "3"),
            ('Префикс для "Инвентаризации: приход на склад"', "4"),
            ('Префикс для "Перемещение между площадками дистрибутора (расход)"', "5"),
            ('Префикс для "Перемещение между площадками дистрибутора (приход)"', "6"),
            ('Префикс для "Списание со склада (производство, фасовка)"', "7"),
            ('Префикс для "Приход на склад (производство, фасовка)"', "8"),
        )
        for label, value in prefixes:
            base.input(label=label, value=value)

    with allure.step("3 - Sozlamani saqlab main formaga qaytishni tekshirish"):
        base.click(name="Сохранить", exact=True)
        base.expect_page(heading="Интеграция OPTIMUM", url="optimum")
        base.click(name="Настройки", exact=True)
        for label, value in (prefixes[0], prefixes[-1]):
            base.input(label=label, expect_value=value)
        base.click(name="Закрыть", exact=True)

    with allure.step("4 - Optimum ZIP downloadini tekshirish"):
        generate_and_verify_download(base, "Сформировать", "optimum", f"optimum_pw{run_suffix}.zip", expected_suffix=".zip")


# ----------------------------------------------------------------------------------------------------------------------

@allure.title("Report-04 - Optimum sozlamalari va ZIP eksporti")
def test_report_optimum(page):
    run_report_optimum_check(page)
