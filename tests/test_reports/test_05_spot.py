import re
from collections import Counter
from datetime import datetime, timedelta

import allure
import pytest

from tests.shared.amounts import parse_amount
from tests.test_reports.flow_report.report_helpers import (
    archive_files,
    check_numbers,
    check_report_activity,
    check_report_stock,
    delimited_rows,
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
from utils.date_utils import resolve_date

pytestmark = [
    pytest.mark.ui_group("Report", independent=True),
    allure.epic("Report Group"),
    allure.feature("Integration Report"),
    allure.story("Spot 2D"),
]


# ----------------------------------------------------------------------------------------------------------------------

def _check_spot(path, end, setup):
    fields = {
        "delivery.csv": ("Дата", "Количество", "Сумма отгрузки"),
        "stocks.csv": ("Дата", "Количество", "Код склада", "Код продукта дистрибьютора", "Сумма в закупочных ценах"),
        "clients.csv": ("Код клиента ERP", "Название клиента"),
        "ttoptions.csv": ("Код клиента ERP", "Название ТТ"),
        "ta.csv": ("Код ТА", "Имя ТА"),
        "cancellations.csv": ("Дата", "Количество", "Номер документа"),
        "receive.csv": ("Дата", "Количество", "ID прихода"),
        "sku.csv": ("Код продукта дистрибьютора", "Название продукта"),
        "warehouses.csv": ("Код склада", "Название склада"),
    }
    counts = {}
    names, quantities, amounts = {}, Counter(), Counter()
    for name, content in archive_files(path, fields).items():
        header, rows = delimited_rows(name, content, ";", ("ID дистрибьютора", *fields[name]))
        counts[name] = len(rows)
        if name == "sku.csv":
            for row in rows:
                identity = row[header.index("Код продукта дистрибьютора")]
                if not identity or identity in names:
                    raise AssertionError("Spot2D sku.csv: mahsulot IDsi yo‘q yoki takrorlangan")
                names[identity] = row[header.index("Название продукта")]
        if "Дата" not in fields[name]:
            continue
        for index, row in enumerate(rows, 2):
            value = row[header.index("Дата")].strip()
            day = datetime.strptime(value, "%Y%m%d").date() if value.isdigit() else resolve_date(value)
            if not end - timedelta(days=45) <= day <= end:
                raise AssertionError(f"Spot2D {name}, {index}-qator: {day} sana davrdan tashqarida")
            check_numbers(name, index, header, row, ("Количество", "Сумма отгрузки", "Сумма в закупочных ценах"))
            if name == "stocks.csv" and day == end:
                identity = row[header.index("Код продукта дистрибьютора")]
                quantities[identity] += parse_amount(row[header.index("Количество")])
                amounts[identity] += parse_amount(row[header.index("Сумма в закупочных ценах")])
    export_summary(counts, details=("delivery.csv", "stocks.csv", "cancellations.csv", "receive.csv"))
    with allure.step("Setup mahsulotlari, bugungi qoldiq va xarid qiymatini API bilan solishtirish"):
        check_report_stock(setup, end, names=names, quantities=quantities, amounts=amounts)
    with allure.step("delivery.csv va receive.csv yozuvlari bor-yo‘qligini API bilan solishtirish"):
        check_report_activity(setup, end - timedelta(days=45), end, sales=counts["delivery.csv"], receipts=counts["receive.csv"])


def run_report_spot_check(page):
    """Testcase: Spot2D period/settings contracti va yangi template bilan ZIP downloadini tekshirish.

    1. Setup filialida Spot2D reportini ochib period defaultlarini tekshirish.
    2. Settings modalida VAT va optional flag defaultlarini tekshirish.
    3. Har bir run uchun yangi template required maydon va fayl kontrakti bilan yaratish.
    4. CSV sanalari, mahsulotlar, qoldiq, xarid qiymati hamda sotuv va kirim mavjudligini tekshirish.
    """
    setup = group_report_setup()
    base, run_suffix, today = start_admin_report(page, filial_name=setup["filial_name"])
    template_name = f"Spot2D-pw{run_suffix}"

    with allure.step("1 - Spot2D reporti va period defaultlarini tekshirish"):
        open_report(base, "spot", re.compile(r"^\s*Spot2D\(\d+\)\s*$"))
        base.radio(label="Последние 45 дней", expect_checked=True)
        base.radio(label="Пользовательский период", expect_checked=False)
        base.date_picker(label="Дата окончания периода", date=today - timedelta(days=1), auto_fill=True)

    with allure.step("2 - Settings VAT va optional flag defaultlarini tekshirish"):
        base.click(name=re.compile(r"^Настройк[аи]$"), exact=True)
        base.checkbox(label="Разделить по дням (файл receive)", expect_checked=False)
        base.checkbox(label="Дублировать Код клиента ERP (ID#ID)", expect_checked=False)
        base.radio(label="Системный ввод НДС(%)", expect_checked=True)
        base.radio(label="Ручной ввод НДС(%)", expect_checked=False)
        base.text("Сброс настроек", root=page)
        base.click(name="Закрыть", exact=True)

    with allure.step("3 - Har bir run uchun yangi Spot2D templateini yaratish"):
        template = find_report_template(base, "spot_template_list", "Шаблоны Spot2D", template_name)
        if template is None:
            base.click(name="Добавить", exact=True)
            base.expect_page(heading="Шаблон Spot2D (создание)", root=page)  # navigation: same-url - A2 opens creation in a nested drawer.
            fill_group_template(base, template_name, setup["product_group_name"])
            base.checkbox(label="Подтипы характеристик", expect_checked=True)
            base.checkbox(label="Активный", expect_checked=True, root=page.get_by_role("main").last)
            base.text("Файл : delivery", "Файл : stocks", "Файл : clients", "Файл : receive", "Файл : warehouse", root=page)
            template = save_report_template(base, "spot", template_name, group_id=setup["product_group_id"])
            base.expect_page(heading=re.compile(r"^\s*Spot2D\(\d+\)\s*$"), url="spot")
        else:
            base.click(name="Закрыть", exact=True, root=page.get_by_role("main").last)
            base.expect_page(heading=re.compile(r"^\s*Spot2D\(\d+\)\s*$"), url="spot")
            base.b_input(label="Шаблон", value=template_name, clear=True)

    with allure.step("4 - Bugungi kunni ham qamrab olgan Spot2D CSV fayllarini tekshirish"):
        base.b_input(label="Шаблон", expect_value=template_name)
        base.date_picker(label="Дата окончания периода", date=today)
        with report_request(page, "spot", setup, dates={"date": today}, template=template):
            path = generate_and_verify_download(base, "Сформировать", "Spot2D", f"Spot2D_pw{run_suffix}.zip", expected_suffix=".zip")
        _check_spot(path, today, setup)


# ----------------------------------------------------------------------------------------------------------------------

@allure.title("Report-05 - Spot2D settings, template va ZIP eksporti")
def test_report_spot(page):
    run_report_spot_check(page)
