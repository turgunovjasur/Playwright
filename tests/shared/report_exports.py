"""Rows from Smartup reports opened through the web menu."""
import warnings
from time import monotonic
from urllib.parse import parse_qs, urlsplit

from openpyxl import load_workbook
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from utils.base_pages.auto_base_page import AutoBasePage


DOWNLOAD_TIMEOUT = 60_000
TURNOVER_REPORT = 'anor/rep/person_turnovers'


def _report_download(page, click, endpoint):
    """Chromium delivers files to the opener but 401s to a new popup."""
    downloads, popups, denials = [], [], set()

    def received(download):
        if download.url.partition('?')[0] == endpoint:
            downloads.append(download)

    def opened(popup):
        popups.append(popup)

    def observe(response):
        if (response.status == 401 and response.request.method == 'GET'
                and response.request.is_navigation_request()
                and response.url.partition('?')[0] == endpoint):
            denials.add(response.url)

    # Keep listeners installed across the click and every event wait, including
    # a fast download that finishes before click() returns.
    page.on('download', received)
    page.on('popup', opened)
    page.context.on('response', observe)
    try:
        deadline = monotonic() + DOWNLOAD_TIMEOUT / 1000
        click()
        while not downloads:
            for popup in popups:
                if not popup.is_closed() and popup.url in denials:
                    url = popup.url
                    reason = popup.locator('body').inner_text().strip()
                    popup.close()
                    return None, (url, reason)
            remaining = int((deadline - monotonic()) * 1000)
            if remaining <= 0:
                raise PlaywrightTimeoutError('Excel hisobotini yuklash 60 soniyada boshlanmadi')
            try:
                # The sync API waits on a single event. Check for popup denial
                # between waits without losing the original download deadline.
                page.wait_for_event('download', timeout=min(remaining, 1000))
            except PlaywrightTimeoutError:
                continue
        return downloads[0], None
    finally:
        page.context.remove_listener('response', observe)
        page.remove_listener('popup', opened)
        page.remove_listener('download', received)


def _download(page, button):
    base = AutoBasePage(page)

    def click():
        base.click(name=button, exact=True)

    verify = getattr(page, '_smartup_verify_report_session', None)
    route = urlsplit(page.url)
    prefix, marker, report = route.path.partition('/a2/')
    if not verify or not marker or report != TURNOVER_REPORT:
        with page.expect_download(timeout=DOWNLOAD_TIMEOUT) as pending:
            click()
        return pending.value

    endpoint = route._replace(path=prefix + '/b/' + report + ':run', query='', fragment='').geturl()
    download, denied = _report_download(page, click, endpoint)
    if denied is None:
        return download
    url, reason = denied
    query = parse_qs(urlsplit(url).query, keep_blank_values=True)
    if (query.get('rt') != ['xlsx'] or len(query.get('-user_id', [])) != 1
            or len(query.get('-filial_id', [])) != 1):
        raise AssertionError('Excel hisobotining foydalanuvchisi yoki filiali aniqlanmadi')
    with verify(reason, query['-user_id'][0], query['-filial_id'][0]):
        if page.url != route.geturl():
            raise AssertionError('Hisobot sahifasi o‘zgardi. Qayta so‘ralmadi.')
        download, denied = _report_download(page, click, endpoint)
        if denied is not None:
            raise AssertionError('Excel hisoboti sessiya tekshirilgach ham HTTP 401 qaytardi')
        if download.url != url:
            raise AssertionError('Qayta yuklangan hisobot so‘rovi dastlabki so‘rovga mos emas')
    return download


def export_rows(page, button):
    download = _download(page, button)
    with download.path().open("rb") as stream:
        # Smartup exports can omit the Normal style. We only read cell values.
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message=r"^Workbook contains no default style, apply openpyxl's default$", category=UserWarning, module=r"^openpyxl\.styles\.stylesheet$")
            workbook = load_workbook(stream, read_only=True, data_only=True)
        try:
            return list(workbook.active.values)
        finally:
            workbook.close()


def records(rows, fields):
    for index, row in enumerate(rows):
        if all(field in row for field in fields):
            return [dict(zip(row, data)) for data in rows[index + 1:]]
    raise AssertionError(f"Excel hisobotida kerakli ustunlar topilmadi: {fields}")


def dimension(base, field, kind="Строка"):
    base.click(name=field, exact=True)
    base.click(locator=base.page.get_by_text(kind, exact=True).filter(visible=True))
    base.click(name=field, exact=True)


def open_sales_report(base, *measures, include_drafts=False):
    base.navigate_to(tab="Продажа", name="Конструктор отчётов по продажам")
    base.expect_page(url="trade/rep/mbi/tdeal/order")
    if include_drafts:
        # Removing the default archive filter also includes drafts.
        dimension(base, "Статус", "Фильтр")
    dimension(base, "Заказ")
    dimension(base, "ТМЦ")
    for field in measures:
        dimension(base, field, "Значение")
