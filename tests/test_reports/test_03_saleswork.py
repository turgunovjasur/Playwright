import re
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timedelta

import allure
import pytest

from tests.shared.amounts import parse_amount
from tests.test_reports.flow_report.report_helpers import (
    archive_files,
    check_report_activity,
    check_report_stock,
    export_summary,
    fill_group_template,
    start_admin_report,
    find_report_template,
    generate_and_verify_download,
    group_report_setup,
    open_report,
    report_request,
    save_report_template,
)

pytestmark = [
    pytest.mark.ui_group("Report", independent=True),
    allure.epic("Report Group"),
    allure.feature("Integration Report"),
    allure.story("SalesWork"),
]


# ----------------------------------------------------------------------------------------------------------------------

def run_report_saleswork_check(page):
    """Testcase: yangi SalesWork templatei bilan ZIP eksportini tekshirish.

    1. Setup filialida SalesWork reportini ochib period defaultlarini tekshirish.
    2. Har bir run uchun yangi template required maydon va defaultlari bilan yaratish.
    3. Template main formada tanlanganini tekshirish.
    4. Tanlangan XML bo‘limlari va savdo nuqtalarining kompaniyalarga bog‘lanishini tekshirish.
    5. Mahsulotlar va keyingi kun boshidagi qoldiqlarni bugungi API qoldig‘i bilan solishtirish.
    6. Sotuv va kirim bor-yo‘qligini API bilan solishtirish.
    """
    setup = group_report_setup()
    base, run_suffix, today = start_admin_report(page, filial_name=setup["filial_name"])
    template_name = f"SalesWork-pw{run_suffix}"

    with allure.step("1 - SalesWork reporti va period defaultlarini tekshirish"):
        open_report(base, "saleswork", "Saleswork")
        base.date_picker(label="Дата начала периода", date=today.replace(day=1), auto_fill=True)
        base.date_picker(label="Дата окончания периода", date=today, auto_fill=True)

    with allure.step("2 - Har bir run uchun yangi SalesWork templateini yaratish"):
        template = find_report_template(base, "saleswork_template_list", "Шаблоны SalesWorks", template_name)
        if template is None:
            base.click(name="Создать", exact=True)
            base.expect_page(heading="Шаблон Saleswork (Создание)", url=re.compile(r"saleswork_template(?:\+|%2[bB])add(?:[?#]|$)"))
            fill_group_template(base, template_name, setup["product_group_name"])
            base.checkbox(label="Активный", expect_checked=True)
            base.checkbox(label="Подтипы характеристик", expect_checked=True)
            base.radio(label="MarevenFoodCentral", expect_checked=True)
            base.radio(label="KimberlyClark", expect_checked=False)
            base.checkbox(label="ParentCompanies", expect_checked=True)
            base.checkbox(label="Outlets", expect_checked=True)
            base.checkbox(label="ArchivedStocks", expect_checked=True)
            base.checkbox(label="LocalProducts", expect_checked=True)
            base.checkbox(label="OutletDebts", expect_checked=False)
            base.checkbox(label="SalOuts", expect_checked=True)
            base.checkbox(label="SalIns", expect_checked=True)
            template = save_report_template(base, "saleswork", template_name, group_id=setup["product_group_id"])
            base.expect_page(heading=re.compile(r"^\s*Saleswork\s*$"), url=re.compile(r"/trade/rep/integration/saleswork$"))
        else:
            base.click(name="Закрыть", exact=True, root=page.get_by_role("main").last)
            base.expect_page(heading=re.compile(r"^\s*Saleswork\s*$"), url=re.compile(r"/trade/rep/integration/saleswork$"))
            base.b_input(label="Шаблон", value=template_name, clear=True)

    with allure.step("3 - Template main formada tanlanganini tekshirish"):
        base.b_input(label="Шаблон", expect_value=template_name)

    with allure.step("4 - SalesWork XML bo‘limlari va savdo nuqtalarining kompaniyalarga bog‘lanishi"):
        # ArchivedStocks uses opening balances. Today's postings appear at tomorrow's midnight.
        opening = today + timedelta(days=1)
        base.date_picker(label="Дата окончания периода", date=opening)
        with report_request(page, "saleswork", setup, dates={"begin_date": today.replace(day=1), "end_date": opening}, template=template):
            path = generate_and_verify_download(base, "Экспорт", "sales_work", f"sales_work_pw{run_suffix}.zip", expected_suffix=".zip")
        sections = ("ParentCompanies", "Outlets", "ArchivedStocks", "LocalProducts", "SalOuts", "SalIns")
        files = archive_files(path, [f"{name}.xml" for name in sections])
        groups = {}
        for name in sections:
            root = ET.fromstring(files[f"{name}.xml"])
            tag = "ArchivedLocalStocks" if name == "ArchivedStocks" else name
            if root.tag != "ROOT" or len(root) != 1 or root[0].tag != tag:
                raise AssertionError(f"SalesWork {name}.xml: ROOT/{tag} bo‘limi kutilgan")
            groups[name] = root[0]
        export_summary({name: len(group) for name, group in groups.items()}, details=("SalOuts", "SalIns", "ArchivedStocks"))
        companies = {item.get("PCOMP_CODE") for item in groups["ParentCompanies"] if item.tag == "ParentCompany"}
        if not companies or not all(companies) or not len(groups["Outlets"]):
            raise AssertionError("SalesWork: kompaniya kodi yoki savdo nuqtalari yo‘q")
        for index, outlet in enumerate(groups["Outlets"], 1):
            if outlet.tag != "Outlet" or not outlet.get("OL_ID") or outlet.get("PCOMP_CODE") not in companies:
                raise AssertionError(f"SalesWork Outlets.xml: {index}-savdo nuqtasi IDsi yoki ParentCompanies bilan bog‘lanishi noto‘g‘ri")

    with allure.step(f"5 - LocalProducts va {opening} kun boshidagi ArchivedStocks qoldiqlarini API bilan solishtirish"):
        names, codes, quantities = {}, {}, Counter()
        for product in groups["LocalProducts"]:
            identity = product.get("LOCALCODE")
            if product.tag != "LocalProduct" or not identity or identity in names:
                raise AssertionError("SalesWork LocalProducts.xml: LOCALCODE yo‘q yoki takrorlangan")
            names[identity], codes[identity] = product.get("NAME"), product.get("CODE")
        for stock in groups["ArchivedStocks"]:
            identity = stock.get("LOCALCODE")
            day = datetime.fromisoformat(stock.attrib["DATE"]).date()
            if stock.tag != "ArchivedLocalStock" or identity not in names or not today.replace(day=1) <= day <= opening:
                raise AssertionError(f"SalesWork ArchivedStocks.xml: mahsulot yoki sana mos emas ({identity}, {day})")
            if day == opening:
                quantities[identity] += parse_amount(stock.attrib["STOCK"])
        check_report_stock(setup, today, names=names, quantities=quantities, codes=codes)

    with allure.step("6 - SalOuts va SalIns yozuvlari bor-yo‘qligini API bilan solishtirish"):
        check_report_activity(setup, today.replace(day=1), opening, sales=len(groups["SalOuts"]), receipts=len(groups["SalIns"]))


# ----------------------------------------------------------------------------------------------------------------------

@allure.title("Report-03 - SalesWork template va ZIP eksporti")
def test_report_saleswork(page):
    run_report_saleswork_check(page)
