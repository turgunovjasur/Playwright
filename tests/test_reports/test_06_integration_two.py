import re
import xml.etree.ElementTree as ET
from contextlib import contextmanager
from urllib.parse import unquote, urlsplit
from uuid import uuid4

import allure
import pytest

from tests.shared.authorization import authorization
from tests.test_reports.flow_report.report_helpers import generate_and_verify_download, open_report
from utils.base_pages import UI_TIMEOUT_MS
from utils.base_pages.auto_base_page import AutoBasePage
from utils.date_utils import format_date

# Report-06 uchun 1 = lokal XML javobi, 0 = Monolith bilan haqiqiy aloqa.
INTEGRATION_TWO_DEMO = 1
# Bo‘sh qiymat Smartup’da saqlangan URLni o‘zgartirmaydi.
INTEGRATION_TWO_XML_URL = "https://integration-two.invalid/xml" if INTEGRATION_TWO_DEMO else ""

pytestmark = [
    pytest.mark.ui_group("Report", independent=True),
    allure.epic("Report Group"),
    allure.feature("Integration Report"),
    allure.story("Integration Two"),
]


# Demo settings live only on this page. Smartup still generates the export XML.
@contextmanager
def _monolith_transport(page):
    if type(INTEGRATION_TWO_DEMO) is not int or INTEGRATION_TWO_DEMO not in (0, 1):
        raise ValueError("INTEGRATION_TWO_DEMO faqat 0 yoki 1 bo‘lishi kerak")
    if INTEGRATION_TWO_DEMO == 0:
        yield
        return

    pattern = re.compile(r"/b/trade/rep/integration/integration_two(?:(?::|%3[Aa])(?:get_request|post_request|model)|(?:\$|%24)save)(?:\?|$)")
    calls = []
    settings = {}

    def respond(route):
        operation = unquote(urlsplit(route.request.url).path).rsplit("integration_two", 1)[1][1:]
        if operation == "model":
            if not settings:
                route.continue_()
                return
            response = route.fetch()
            model = response.json()
            # The A2 form reloads the model after Save. Keep the server's metadata.
            if not isinstance(model, list) or len(model) < 3 or not isinstance(model[2], dict):
                raise AssertionError("Monolith: sozlamalar modeli kutilgan formatda emas")
            model[2].update({key: value for key, value in settings.items() if key in model[2]})
            route.fulfill(response=response, json=model)
            return
        calls.append(operation)
        if operation == "save":
            settings.update(route.request.post_data_json)
            route.fulfill(status=200, content_type="text/plain", body="")
            return
        route.fulfill(
            status=200,
            content_type="application/xml; charset=utf-8",
            body='<?xml version="1.0" encoding="UTF-8"?><extdata/>',
        )

    allure.dynamic.parameter("Monolith", "Demo · sozlamalar va tashqi almashinuv lokal")
    page.route(pattern, respond)
    try:
        yield
        if settings.get("url") != INTEGRATION_TWO_XML_URL or not settings.get("price_type_id"):
            raise AssertionError("Monolith demo: saqlash so‘rovida URL yoki narx turi noto‘g‘ri")
        if "get_request" not in calls or "post_request" not in calls:
            raise AssertionError("Demo mock: Monolith GET va POST oqimlari bajarilmadi")
    finally:
        page.unroute(pattern, respond)
        allure.attach("\n".join(calls), name="Monolith local mock calls", attachment_type=allure.attachment_type.TEXT)


# ----------------------------------------------------------------------------------------------------------------------

def _select_period_export(base, label):
    base.radio(label=label, click=True, expect_checked=True)
    base.date_picker(label="Начало периода", date="today")
    base.date_picker(label="Конец периода", date="today")


def _download_xml(base, mode, suffix, *, action, scheme=None):
    endpoint = f"/trade/rep/integration/integration_two${action}"
    with base.page.expect_response(lambda r: unquote(urlsplit(r.url).path).endswith(endpoint), timeout=UI_TIMEOUT_MS) as pending:
        path = generate_and_verify_download(base, "Генерировать", None, f"integration_two_{mode}_pw{suffix}.xml", expected_suffix=".xml")
    response = pending.value
    if not response.ok:
        raise AssertionError(f"Monolith {mode}: {action} HTTP {response.status} qaytardi")
    if action not in ("import_deal", "export_status"):
        params = response.request.post_data_json
        if params.get("begin_date") != format_date() or params.get("end_date") != format_date():
            raise AssertionError(f"Monolith {mode}: bugungi sana yuborilmadi")
        if action == "export_input" and not params.get("filial_id"):
            raise AssertionError("Monolith: kirim eksportida tanlangan istisno yuborilmadi")
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        raise AssertionError(f"Monolith {mode}: XML fayli buzilgan") from exc
    allure.attach(root.tag, name=f"{mode}-xml-root", attachment_type=allure.attachment_type.TEXT)
    if root.tag != "extdata":
        raise AssertionError(f"Monolith {mode}: extdata o‘rniga {root.tag} qaytdi")
    if scheme:
        data = root.find(f"./scheme[@name='{scheme}'][@request='set']/data")
        if data is None:
            raise AssertionError(f"Monolith {mode}: {scheme} eksportining data bo‘limi topilmadi")


def run_report_integration_two_check(page):
    """Testcase: Monolith settings va oltita exchange mode XML faylini tekshirish.

    1. Administration filialida Integration Two reportini ochish.
    2. Sozlamalarni tekshirish. Demo rejimida o‘zgarishlar faqat brauzerda qoladi.
    3. Import order XML downloadini tekshirish.
    4. Export order XML downloadini tekshirish.
    5. Export status XML downloadini tekshirish.
    6. Export balance XML downloadini tekshirish.
    7. Export input XML downloadini tekshirish.
    8. Export internal movement XML downloadini tekshirish.
    """
    with _monolith_transport(page):
        base = AutoBasePage(page)
        run_suffix = uuid4().hex[:8]
        xml_url = INTEGRATION_TWO_XML_URL.strip()

        authorization(page, who="admin")

        with allure.step("1 - Administration filialida Integration Two reportini ochish"):
            base.switch_filial(name="Администрирование")
            open_report(base, "integration_two", timeout=UI_TIMEOUT_MS)
            base.expect_page(heading="Интеграция с системой монолит", url="integration_two")

        with allure.step("2 - Monolith endpoint preconditioni va report filterlarini saqlash"):
            base.click(name="Настройки", exact=True)
            base.input(label="User", expect_value=re.compile(r"\S"))
            if xml_url:
                base.input(label="URL", value=xml_url, expect_value=xml_url)
            endpoint = base.input(label="URL", expect_value=re.compile(r"^https?://\S+$"), return_value=True)
            if not INTEGRATION_TWO_DEMO and (urlsplit(endpoint).hostname or "").endswith(".invalid"):
                raise AssertionError("Monolith: haqiqiy almashinuv uchun demo URL ishlatilmaydi")
            if not base.b_input(label="Тип цены", return_value=True):
                base.b_input(label="Тип цены", select_first=True)
            base.b_input(label="Тип цены", expect_value=re.compile(r"\S"))
            base.input(label="Ед. измерения (количество)", expect_value="шт", value="шт")
            base.input(label="Ед. измерения (блок)", expect_value="шт", value="шт")

            base.checkbox(label="Редактирование контрагента", checked=True)
            base.checkbox(label="Отправлять данные по всем заказам", checked=True)
            base.checkbox(label="Игнорировать обновление существующих заказов", checked=True)
            base.checkbox(label="Отображать код владельца", checked=True)

            base.b_input(label="Характеристика ТМЦ", value="Группа", clear=True)
            base.checkbox(label="Подтипы характеристик ТМЦ", expect_checked=True)
            base.b_input(label="Характеристики юридических лиц", value="Группа", clear=True)
            if not base.b_input(label="Подтипы характеристик", return_value=True):
                base.b_input(label="Подтипы характеристик", select_first=True)
            base.b_input(label="Подтипы характеристик", expect_value=re.compile(r"\S"))
            base.click(name="Сохранить", exact=True)
            base.click(name="Закрыть", exact=True)
            base.expect_page(heading="Интеграция с системой монолит", url="integration_two")

        with allure.step("3 - Import order XML downloadini tekshirish"):
            base.radio(label="Импорт заказа", click=True, expect_checked=True)
            _download_xml(base, "import_order", run_suffix, action="import_deal")

        with allure.step("4 - Export order XML downloadini tekshirish"):
            _select_period_export(base, "Экспорт заказа")
            _download_xml(base, "export_order", run_suffix, action="export_deal", scheme="CRMDespatchEx")

        with allure.step("5 - Export status XML downloadini tekshirish"):
            base.radio(label="Экспорт статусов", click=True, expect_checked=True)
            _download_xml(base, "export_status", run_suffix, action="export_status", scheme="CRMOrderStatus")

        with allure.step("6 - Export balance XML downloadini tekshirish"):
            _select_period_export(base, "Экспорт остатков")
            _download_xml(base, "export_balance", run_suffix, action="export_balance", scheme="CRMWhBalanceEx")

        with allure.step("7 - Export input XML downloadini tekshirish"):
            _select_period_export(base, "Экспорт приходов")
            base.multiselect(label="Исключение по организациям (только для экспорта приходов)", select_first=True)
            _download_xml(base, "export_input", run_suffix, action="export_input", scheme="CRMDespatchEx")

        with allure.step("8 - Export internal movement XML downloadini tekshirish"):
            _select_period_export(base, "Экспорт внутренних перемещений")
            _download_xml(base, "export_movement", run_suffix, action="export_movements", scheme="CRMDespatchEx")

# ----------------------------------------------------------------------------------------------------------------------

@allure.title("Report-06 - Integration Two settings va oltita XML")
def test_report_integration_two(page):
    run_report_integration_two_check(page)
