import os
import re
from uuid import uuid4
from zipfile import ZipFile

import allure
import pytest

from tests.shared.authorization import authorization, current_company_code
from tests.test_reports.flow_report.report_helpers import (
    DOWNLOAD_DIR, find_report_template, generate_and_verify_download, open_report,
)
from utils.base_pages.auto_base_page import AutoBasePage
from utils.data_store import load_data_file

pytestmark = [
    pytest.mark.ui_group("Report", independent=True),
    allure.epic("Report Group"),
    allure.feature("Integration Report"),
    allure.story("CisLink"),
]


# ----------------------------------------------------------------------------------------------------------------------

def run_report_cislink_check(page):
    """Testcase: yangi CisLink templatei bilan report ZIP downloadini tekshirish.

    1. Setup baseline'dagi filialda CisLink reportini ochish.
    2. Har bir run uchun setup narx turi bilan yangi template yaratish.
    3. Main formada template tanlab, period va `До` sanasini sozlash.
    4. CisLink reportini generate qilib non-empty ZIP downloadni tekshirish.
    """
    setup = load_data_file()
    if (str(setup.get("url", "")).rstrip("/") != os.environ["COMPANY_URL"].rstrip("/")
            or str(setup.get("company_code")) != current_company_code()):
        raise AssertionError("CisLink uchun joriy server va kompaniyaga mos setup ma’lumoti kerak.")
    filial_name = setup.get("filial_name")
    price_type_name = setup.get("price_type_name_UZB")
    if not filial_name or not price_type_name:
        raise AssertionError("CisLink uchun setup yaratgan filial_name va price_type_name_UZB kerak.")
    base = AutoBasePage(page)
    run_suffix = uuid4().hex[:8]
    template_name = f"CisLink-pw{run_suffix}"

    authorization(page, who="admin")
    base.switch_filial(name=filial_name)

    with allure.step("1 - Setup filialida CisLink reportini ochish"):
        open_report(base, "cislink", re.compile(r"^\s*CisLink\(7008\)\s*$"))
        base.radio("Последние 45 дней", expect_checked=True)
        base.radio("Пользовательский период", expect_checked=False)
        base.text("Сформировать", "Шаблоны", "Закрыть")

    with allure.step("2 - Har bir run uchun yangi CisLink templateini yaratish"):
        if find_report_template(base, "cislink_template_list", "Шаблоны CisLink(7008)", template_name) is None:
            base.click(name="Добавить", exact=True)
            base.expect_page(heading="Шаблоны CisLink(7008) (создание)", root=page)  # navigation: same-url - A2 opens creation in a nested drawer.
            base.input(label="Название", value=template_name)
            base.input(label=re.compile(r'^\s*Значение поля.*manfid.*'), value="test")
            base.checkbox(label="Активный", expect_checked=True, root=page.get_by_role("main").last)
            base.radio("Табуляция", expect_checked=True)
            base.radio("ANSI", expect_checked=True)
            base.b_input(label="Характеристики", value="Группа")
            base.b_input(label="Продуктовое направление", value="Группа")
            base.checkbox(label="Подтипы характеристик", expect_checked=True)
            base.b_input(label="Тип цены", value=price_type_name)
            base.click(name="Сохранить", exact=True)
            base.expect_page(heading=re.compile(r"^\s*CisLink\(7008\)\s*$"), url=re.compile(r"/trade/rep/integration/cislink$"))
        else:
            base.click(name="Закрыть", exact=True, root=page.get_by_role("main").last)
            base.expect_page(heading=re.compile(r"^\s*CisLink\(7008\)\s*$"), url=re.compile(r"/trade/rep/integration/cislink$"))
            base.b_input(label="Шаблон", value=template_name, clear=True)
        base.b_input(label="Шаблон", expect_value=template_name)
        saved = find_report_template(base, "cislink_template_list", "Шаблоны CisLink(7008)", template_name)
        assert saved is not None, f"Saqlangan CisLink shabloni topilmadi: {template_name}"
        base.grid(template_name, "Активный")
        base.click(name="Закрыть", exact=True, root=page.get_by_role("main").last)
        base.expect_page(heading=re.compile(r"^\s*CisLink\(7008\)\s*$"), url=re.compile(r"/trade/rep/integration/cislink$"))

    with allure.step("3 - Template, period va report sanasini sozlash"):
        base.b_input(label="Шаблон", value=template_name, clear=True)
        base.radio("Последние 45 дней", expect_checked=True)
        base.date_picker(label="До", date="today", auto_fill=True)
        base.b_input(label="Шаблон", expect_value=template_name)

    with allure.step("4 - CisLink ZIP downloadini tekshirish"):
        filename = f"cislink_pw{run_suffix}.zip"
        generate_and_verify_download(base, "Сформировать", "cislink", filename, expected_suffix=".zip")
        with ZipFile(DOWNLOAD_DIR / filename) as archive:
            assert any(not item.is_dir() for item in archive.infolist()), "CisLink ZIP ichida fayl yo‘q"
            assert archive.testzip() is None, "CisLink ZIP ichidagi fayl buzilgan"


# ----------------------------------------------------------------------------------------------------------------------

@allure.title("Report-01 - CisLink template va ZIP eksporti")
def test_report_cislink(page):
    run_report_cislink_check(page)
