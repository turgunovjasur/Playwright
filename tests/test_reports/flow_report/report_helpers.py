"""Report group uchun umumiy route va download helperlari."""

from datetime import datetime
from pathlib import Path
from uuid import uuid4
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET

import allure
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from utils.base_pages.auto_base_page import AutoBasePage
from tests.shared.authorization import authorization
from tests.shared.list_search import find_list_record
from utils.base_pages import UI_TIMEOUT_MS

DOWNLOAD_DIR = Path("test-results/downloads")
REPORT_DOWNLOAD_TIMEOUT = UI_TIMEOUT_MS


# ----------------------------------------------------------------------------------------------------------------------

def start_admin_report(page, *, filial_name=None):
    base = AutoBasePage(page)
    run_suffix = uuid4().hex[:8]
    month_start = datetime.now().replace(day=1)
    authorization(page, who="admin")
    if filial_name is None:
        base.switch_filial(first_filial=True)
    else:
        base.switch_filial(name=filial_name)
    return base, run_suffix, month_start


def open_report(base, route, heading=None, timeout=UI_TIMEOUT_MS):
    """Menyuda yo'q integration reportni umumiy route API orqali ochadi."""
    base.open_route(f"trade/rep/integration/{route}", heading=heading, timeout=timeout)


def find_report_template(base, table, heading, name):
    """Drawer sarlavhasi jadvaldan oldin chiqadi. Dastlabki yuklanish qidiruvni tozalashi mumkin."""
    def loaded(response):
        return (response.request.method == "POST"
                and unquote(urlsplit(response.url).path).endswith(f"/{table}:table"))

    with base.page.expect_response(loaded, timeout=UI_TIMEOUT_MS) as initial:
        base.click(name="Шаблоны", exact=True)
        base.expect_page(heading=heading, root=base.page)  # navigation: same-url - A2 opens the template list in a drawer.
    response = initial.value
    if not response.ok:
        raise AssertionError(f"{table} yuklanmadi, HTTP {response.status}")
    response.finished()
    base.wait_for_loader()
    return find_list_record(base, table, "name", name)


# ----------------------------------------------------------------------------------------------------------------------

def generate_and_verify_download(base, button_name, expected_prefix, save_name, timeout=REPORT_DOWNLOAD_TIMEOUT, expected_suffix=None):
    """Download nomi, hajmi va XML bo'lsa haqiqiy XML kontentini tekshiradi."""
    if expected_prefix is None and expected_suffix is None:
        raise ValueError("Download uchun expected_prefix yoki expected_suffix berilishi kerak")
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
    try:
        with base.page.expect_download(timeout=timeout) as download_info:
            base.click(name=button_name, exact=True, timeout=timeout)
    except PlaywrightTimeoutError as exc:
        alerts = base.page.locator("#biruniAlert:visible, #biruniAlertExtended:visible")
        allure.attach(base.page.url, name=f"{save_name}-url", attachment_type=allure.attachment_type.TEXT)
        allure.attach("\n".join(alerts.all_inner_texts()), name=f"{save_name}-alerts", attachment_type=allure.attachment_type.TEXT)
        allure.attach(base.page.screenshot(full_page=True), name=f"{save_name}-timeout", attachment_type=allure.attachment_type.PNG)
        raise AssertionError(f"{save_name} download {timeout} ms ichida boshlanmadi") from exc
    download = download_info.value

    failure = download.failure()
    if failure:
        raise AssertionError(f"{save_name} download xato bilan tugadi: {failure}")

    suggested = download.suggested_filename
    allure.attach(suggested, name=f"{save_name}-filename", attachment_type=allure.attachment_type.TEXT)
    if expected_prefix is not None and not suggested.startswith(expected_prefix):
        raise AssertionError(f"Kutilmagan fayl nomi: {suggested} (kutilgan prefiks: {expected_prefix})")
    if expected_suffix is not None and not suggested.lower().endswith(expected_suffix.lower()):
        raise AssertionError(f"Kutilmagan fayl nomi: {suggested} (kutilgan suffix: {expected_suffix})")

    target = DOWNLOAD_DIR / save_name
    download.save_as(str(target))
    size = target.stat().st_size
    allure.attach(str(size), name=f"{save_name}-size", attachment_type=allure.attachment_type.TEXT)
    if size <= 0:
        raise AssertionError(f"{save_name} bo'sh (0 bytes)")
    if expected_suffix is not None and expected_suffix.lower() == ".xml":
        try:
            xml_root = ET.parse(target).getroot().tag
        except ET.ParseError as exc:
            raise AssertionError(f"{save_name}: yuklangan fayl yaroqli XML emas") from exc
        allure.attach(xml_root, name=f"{save_name}-xml-root", attachment_type=allure.attachment_type.TEXT)
        if xml_root.rsplit("}", 1)[-1].lower() == "html":
            raise AssertionError(
                f"{save_name}: XML o'rniga HTML sahifa yuklandi; "
                "integratsiya endpointi va server javobini tekshiring"
            )
    return suggested


def fill_group_template(base, name):
    base.input(label="Название", value=name)
    base.b_input(label="Продуктовое направление", value="Группа")
