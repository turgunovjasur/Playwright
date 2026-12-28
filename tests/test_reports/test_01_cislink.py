import re
from collections import Counter
from datetime import datetime, timedelta

import allure
import pytest

from tests.test_reports.flow_report.report_helpers import (
    archive_files,
    check_numbers,
    delimited_rows,
    export_summary,
    find_report_template,
    generate_and_verify_download,
    open_report,
    report_request,
    report_setup,
    save_report_template,
    start_admin_report,
)

pytestmark = [
    pytest.mark.ui_group("Report", independent=True),
    allure.epic("Report Group"),
    allure.feature("Integration Report"),
    allure.story("CisLink"),
]


# ----------------------------------------------------------------------------------------------------------------------

CISLINK_FILES = {f"{name}.txt" for name in "catal gseria gdoc client credit sr wh plname pl plbycl sales order rest proutes eroutes promo disc discfact".split()}


def _read_cislink(path, start, end, price_type, client, manfid):
    files = archive_files(path, CISLINK_FILES)
    required = {
        "plname.txt": ("prname", "manfid"), "client.txt": ("clientname", "manfid"),
        "order.txt": ("doc_number", "doc_date", "manfid"),
        "sales.txt": ("doc_number", "doc_date", "quantity", "amount", "manfid"),
    }
    counts, orders = {}, Counter()
    for name, content in files.items():
        header, rows = delimited_rows(name, content, "\t", required.get(name, ()))
        counts[name] = len(rows)
        if name in required:
            column = header.index("manfid")
            if any(row[column] != manfid for row in rows):
                raise AssertionError(f"CisLink {name}: manfid joriy shablonga mos emas")
        if name == "plname.txt" and not any(row[header.index("prname")] == price_type for row in rows):
            raise AssertionError("CisLink plname.txt ichida setup narx turi topilmadi")
        if name == "client.txt" and not any(row[header.index("clientname")] == client for row in rows):
            raise AssertionError("CisLink client.txt ichida setup mijozi topilmadi")
        if name == "sales.txt":
            for index, row in enumerate(rows, 2):
                check_numbers(name, index, header, row, ("quantity", "amount"))
        if name == "order.txt":
            for index, row in enumerate(rows, 2):
                day = datetime.strptime(row[header.index("doc_date")], "%Y%m%d").date()
                number = row[header.index("doc_number")].strip()
                if not number or not start <= day <= end:
                    raise AssertionError(f"CisLink order.txt, {index}-qator: raqam yoki sana noto‘g‘ri ({day}, davr {start}–{end})")
                orders[day, number] += 1
    export_summary(counts, details=("order.txt", "sales.txt"), label=f"CisLink {end}")
    return orders


def run_report_cislink_check(page):
    """Testcase: yangi CisLink templatei bilan report ZIP downloadini tekshirish.

    1. Setup baseline'dagi filialda CisLink reportini ochish.
    2. Har bir run uchun setup narx turi bilan yangi template yaratish.
    3. Shablonni tanlab, oxirgi 45 kun va avtomatik `До` sanasini tekshirish.
    4. ZIP tarkibi, setup narxi, mijoz va buyurtma sanalarini tekshirish.
    5. Davrni qo‘lda tanlab, ikki eksportdagi umumiy davr buyurtmalarini solishtirish.
    """
    setup = report_setup("price_type_name_UZB")
    price_type_name = setup["price_type_name_UZB"]
    client = f"natural_client-pw{setup['code']}"
    base, run_suffix, today = start_admin_report(page, filial_name=setup["filial_name"])
    template_name = f"CisLink-pw{run_suffix}"
    manfid = f"R{run_suffix[:3]}"

    with allure.step("1 - Setup filialida CisLink reportini ochish"):
        open_report(base, "cislink", re.compile(r"^\s*CisLink\(7008\)\s*$"))
        base.radio("Последние 45 дней", expect_checked=True)
        base.radio("Пользовательский период", expect_checked=False)
        base.text("Сформировать", "Шаблоны", "Закрыть")

    with allure.step("2 - Har bir run uchun yangi CisLink templateini yaratish"):
        template = find_report_template(base, "cislink_template_list", "Шаблоны CisLink(7008)", template_name)
        if template is None:
            base.click(name="Добавить", exact=True)
            base.expect_page(heading="Шаблоны CisLink(7008) (создание)", root=page)  # navigation: same-url - A2 opens creation in a nested drawer.
            base.input(label="Название", value=template_name)
            base.input(label=re.compile(r'^\s*Значение поля.*manfid.*'), value=manfid)
            base.checkbox(label="Активный", expect_checked=True, root=page.get_by_role("main").last)
            base.radio("Табуляция", expect_checked=True)
            base.radio("ANSI", expect_checked=True)
            base.b_input(label="Характеристики", value="Группа")
            base.b_input(label="Продуктовое направление", value="Группа")
            base.checkbox(label="Подтипы характеристик", expect_checked=True)
            base.b_input(label="Тип цены", value=price_type_name)
            template = save_report_template(base, "cislink", template_name)
            base.expect_page(heading=re.compile(r"^\s*CisLink\(7008\)\s*$"), url=re.compile(r"/trade/rep/integration/cislink$"))
        else:
            base.click(name="Закрыть", exact=True, root=page.get_by_role("main").last)
            base.expect_page(heading=re.compile(r"^\s*CisLink\(7008\)\s*$"), url=re.compile(r"/trade/rep/integration/cislink$"))
            base.b_input(label="Шаблон", value=template_name, clear=True)
        base.b_input(label="Шаблон", expect_value=template_name)
        saved = find_report_template(base, "cislink_template_list", "Шаблоны CisLink(7008)", template_name)
        if not saved or str(saved["template_id"]) != str(template["template_id"]):
            raise AssertionError(f"Ro‘yxatda aynan saqlangan CisLink shabloni topilmadi: {template_name}")
        base.grid(template_name, "Активный")
        base.click(name="Закрыть", exact=True, root=page.get_by_role("main").last)
        base.expect_page(heading=re.compile(r"^\s*CisLink\(7008\)\s*$"), url=re.compile(r"/trade/rep/integration/cislink$"))

    with allure.step("3 - Template, period va report sanasini sozlash"):
        base.b_input(label="Шаблон", value=template_name, clear=True)
        base.radio("Последние 45 дней", expect_checked=True)
        base.date_picker(label="До", date=today, auto_fill=True)
        base.b_input(label="Шаблон", expect_value=template_name)

    with allure.step("4 - CisLink TXT fayllari, setup ma’lumotlari va buyurtma sanalari"):
        start = today - timedelta(days=45)
        with report_request(page, "cislink", setup, dates={"begin_date": start, "end_date": today}, template=template):
            path = generate_and_verify_download(base, "Сформировать", "cislink", f"cislink_pw{run_suffix}.zip", expected_suffix=".zip")
        orders = _read_cislink(path, start, today, price_type_name, client, manfid)

    with allure.step("5 - Oxirgi buyurtma kunini chiqarib, umumiy davrdagi buyurtmalarni solishtirish"):
        earlier = max((day for day, _ in orders), default=today) - timedelta(days=1)
        control_start = min(start, earlier)
        base.radio("Пользовательский период", click=True, expect_checked=True)
        base.date_picker(label="Начало", date=control_start)
        base.date_picker(label="Конец", date=earlier)
        base.b_input(label="Шаблон", expect_value=template_name)
        with report_request(page, "cislink", setup, dates={"begin_date": control_start, "end_date": earlier}, template=template):
            path = generate_and_verify_download(base, "Сформировать", "cislink", f"cislink_before_pw{run_suffix}.zip", expected_suffix=".zip")
        previous = _read_cislink(path, control_start, earlier, price_type_name, client, manfid)
        expected = {key: n for key, n in orders.items() if start <= key[0] <= earlier}
        actual = {key: n for key, n in previous.items() if key[0] >= start}
        if expected != actual:
            raise AssertionError(f"CisLink: {start}–{earlier} oralig‘idagi buyurtma raqamlari yoki soni farq qildi")


# ----------------------------------------------------------------------------------------------------------------------

@allure.title("Report-01 - CisLink template va ZIP eksporti")
def test_report_cislink(page):
    run_report_cislink_check(page)
