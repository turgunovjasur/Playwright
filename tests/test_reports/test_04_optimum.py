import xml.etree.ElementTree as ET
from calendar import monthrange
from datetime import timedelta

import allure
import pytest

from tests.test_reports.flow_report.report_helpers import (
    archive_files,
    export_summary,
    start_admin_report,
    generate_and_verify_download,
    open_report,
    report_request,
    report_setup,
)

pytestmark = [
    pytest.mark.ui_group("Report", independent=True),
    allure.epic("Report Group"),
    allure.feature("Integration Report"),
    allure.story("Optimum"),
]


# ----------------------------------------------------------------------------------------------------------------------

def _check_optimum(path, start):
    files = archive_files(path, ("Stocks.xml", "Documents.xml"))
    counts = {}
    for name, content in files.items():
        root = ET.fromstring(content)
        if root.tag != "batch":
            raise AssertionError(f"Optimum {name}: batch o‘rniga {root.tag} qaytdi")
        counts[name] = len(root)
    export_summary(counts, details=tuple(files), label=f"Optimum {start}")
    return counts["Documents.xml"]


def run_report_optimum_check(page):
    """Testcase: Optimum periodi, integration sozlamalari va ZIP downloadini tekshirish.

    1. Setup filialida Optimum reportini ochib period defaultlarini tekshirish.
    2. Product group va sakkizta operation prefiksini real label orqali sozlash.
    3. Sozlamani saqlab main formaga qaytishni tekshirish.
    4. Joriy oy uchun ikkala XML faylni tekshirish.
    5. Uch kalendar oylik davr uchun eksportni tekshirish.
    6. 94 kun farqli davr rad etilishini tekshirish.
    """
    setup = report_setup()
    base, run_suffix, today = start_admin_report(page, filial_name=setup["filial_name"])
    month_start = today.replace(day=1)

    with allure.step("1 - Optimum reporti va period defaultlarini tekshirish"):
        open_report(base, "optimum", "Интеграция OPTIMUM")
        base.date_picker(label="Дата начала", date=month_start, auto_fill=True)
        base.date_picker(label="Конец периода", date=today, auto_fill=True)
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
        base.b_input(label="Продуктовое группа", expect_value="Группа")
        for label, value in prefixes:
            base.input(label=label, expect_value=value)
        base.click(name="Закрыть", exact=True)

    with allure.step("4 - Joriy oy uchun Stocks.xml va Documents.xml"):
        with report_request(page, "optimum", setup, dates={"begin_date": month_start, "end_date": today}):
            path = generate_and_verify_download(base, "Сформировать", "optimum", f"optimum_pw{run_suffix}.zip", expected_suffix=".zip")
        current = _check_optimum(path, month_start)

    with allure.step("5 - Uch kalendar oylik davr uchun Optimum eksporti"):
        year, month = divmod(today.year * 12 + today.month - 1 - 3, 12)
        start = today.replace(year=year, month=month + 1, day=min(today.day, monthrange(year, month + 1)[1]))
        base.date_picker(label="Дата начала", date=start)
        base.date_picker(label="Конец периода", date=today, auto_fill=True)
        with report_request(page, "optimum", setup, dates={"begin_date": start, "end_date": today}):
            path = generate_and_verify_download(base, "Сформировать", "optimum", f"optimum_limit_pw{run_suffix}.zip", expected_suffix=".zip")
        extended = _check_optimum(path, start)
        if extended < current:
            raise AssertionError(f"Optimum: davr kengayganda Documents.xml yozuvlari {current} tadan {extended} taga kamaydi")

    with allure.step("6 - 94 kunlik farq uchun H03-TRADE368-001 ogohlantirishi"):
        # 94 kun uch kalendar oydan ham, kuzatilgan 93 kunlik chegaradan ham uzun.
        base.date_picker(label="Дата начала", date=today - timedelta(days=94))
        base.click(name="Сформировать", exact=True)
        base.close_biruni_alert("H03-TRADE368-001")


# ----------------------------------------------------------------------------------------------------------------------

@allure.title("Report-04 - Optimum sozlamalari va ZIP eksporti")
def test_report_optimum(page):
    run_report_optimum_check(page)
