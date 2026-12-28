"""Report group uchun umumiy route va download helperlari."""

import csv
import io
import json
import os
from contextlib import closing, contextmanager
from decimal import InvalidOperation
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit
from uuid import uuid4
from zipfile import ZipFile

import allure
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from scripts.runner.api_setup_bridge import validate_api_baseline
from tests.api.core.endpoints import orders, warehouse
from tests.api.core.public_client import ExternalAPI
from tests.api.core.state import SetupState
from tests.api.helpers.inventory import balances
from tests.shared.amounts import parse_amount
from tests.shared.authorization import authorization, current_company_code
from tests.shared.list_search import find_list_record
from utils.base_pages import UI_TIMEOUT_MS
from utils.base_pages.auto_base_page import AutoBasePage
from utils.data_store import load_data_file
from utils.date_utils import resolve_date

DOWNLOAD_DIR = Path("test-results/downloads")
REPORT_DOWNLOAD_TIMEOUT = UI_TIMEOUT_MS


# ----------------------------------------------------------------------------------------------------------------------

def report_setup(*required):
    """Faqat joriy muhitdagi setup. Boshqa guruh yaratgan hujjatlar talab qilinmaydi."""
    data = load_data_file()
    # Standalone API Setup writes to test-results/api. Do not replace an
    # explicitly selected working copy or switch away from a mismatched one.
    if not data and not os.getenv("SMARTUP_PLAN_STAGE") and os.environ["COMPANY_CODE"] != "1":
        try:
            data = validate_api_baseline(Path(__file__).resolve().parents[3], os.environ)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise AssertionError("Report uchun saqlangan UI setup yoki tasdiqlangan API setup kerak") from exc
    if str(data.get("url", "")).rstrip("/") != os.environ["COMPANY_URL"].rstrip("/") or str(data.get("company_code")) != str(current_company_code()):
        raise AssertionError("Report uchun joriy server va kompaniyaga mos UI yoki API setup kerak")
    missing = [key for key in ("code", "filial_name", "filial_id", *required) if not data.get(key)]
    if missing:
        raise AssertionError("Report uchun setup ma’lumoti yetishmaydi: " + ", ".join(missing))
    if data["filial_name"] != f"filial-pw{data['code']}":
        raise AssertionError("Report uchun filial nomi setup kodiga mos kelmadi")
    return data


def start_admin_report(page, *, filial_name):
    base = AutoBasePage(page)
    run_suffix = uuid4().hex[:8]
    today = resolve_date()
    authorization(page, who="admin")
    base.switch_filial(name=filial_name)
    return base, run_suffix, today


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


def save_report_template(base, report, name, *, group_id=None):
    """Yangi shablon IDsi aynan shu saqlash javobidan olinadi."""
    endpoint = f"/trade/rep/integration/{report}_template+add$save"
    with base.page.expect_response(lambda r: unquote(urlsplit(r.url).path).endswith(endpoint), timeout=UI_TIMEOUT_MS) as pending:
        base.click(name="Сохранить", exact=True)
    response = pending.value
    if not response.ok:
        raise AssertionError(f"{report}: shablonni saqlash HTTP {response.status} qaytardi")
    if group_id is not None:
        body = response.request.post_data_json
        settings = json.loads(body["settings"]) if report == "saleswork" else body
        if str(settings.get("product_group_id")) != str(group_id):
            raise AssertionError(f"{report}: saqlangan shablonda setup mahsulot guruhi tanlanmagan")
    saved = response.json()
    if not isinstance(saved, dict) or saved.get("name") != name:
        raise AssertionError(f"{report}: saqlangan shablon nomi so‘rovga mos emas")
    return saved


@contextmanager
def report_request(page, report, setup, *, dates, template=None):
    """UI eksportida tanlangan filial, davr va yangi shablon yuborilganini tekshiradi."""
    endpoint = f"/trade/rep/integration/{report}:run"
    expected = {key: day.strftime("%d.%m.%Y") for key, day in dates.items()}
    if template is not None:
        field = "spot_template_id" if report == "spot" else "template_id"
        if not template.get(field):
            raise AssertionError(f"{report}: saqlangan shablon IDsi yo‘q")
        expected[field] = str(template[field])

    # GET downloads can originate in a new tab. POST exports start on the form.
    def outgoing(request):
        return request.method in ("GET", "POST") and unquote(urlsplit(request.url).path).endswith(endpoint)

    with page.context.expect_event("request", predicate=outgoing, timeout=UI_TIMEOUT_MS) as pending:
        yield
    request = pending.value
    query = request.method == "GET"
    expected["-filial_id" if query else "filial_id"] = str(setup["filial_id"])
    if query:
        params = parse_qs(urlsplit(request.url).query)
        values = {key: items[0] for key, items in params.items() if len(items) == 1}
    else:
        values = request.post_data_json
    for key, value in expected.items():
        if str(values.get(key)) != value:
            raise AssertionError(f"{report}: eksport so‘rovidagi {key} tanlangan qiymatga mos emas")


# ----------------------------------------------------------------------------------------------------------------------

def generate_and_verify_download(base, button_name, expected_prefix, save_name, timeout=REPORT_DOWNLOAD_TIMEOUT, expected_suffix=None):
    """Nom va hajmni tekshiradi, formatga xos tekshiruv uchun fayl yo‘lini qaytaradi."""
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
    return target


def archive_files(path, expected):
    """CRC va fayllar to‘plamini tekshiradi. Arxiv diskka ochilmaydi."""
    with ZipFile(path) as archive:
        entries = [item for item in archive.infolist() if not item.is_dir()]
        names = [item.filename for item in entries]
        if len(set(names)) != len(names):
            raise AssertionError(f"{path.name}: ZIP ichida fayl nomi takrorlangan")
        missing, extra = set(expected) - set(names), set(names) - set(expected)
        if missing or extra:
            raise AssertionError(f"{path.name}: ZIP tarkibi mos emas, yetishmaydi {sorted(missing)}, ortiqcha {sorted(extra)}")
        # ZipFile.read() fayl oxirigacha o‘qib CRCni ham tekshiradi.
        return {item.filename: archive.read(item) for item in entries}


def delimited_rows(name, content, delimiter, required):
    """CisLink ANSI TXT va Spot2D CSV. Ayrim ustun nomlari takrorlanishi mumkin."""
    stream = io.TextIOWrapper(io.BytesIO(content), encoding="cp1251", newline="")
    with stream:
        reader = csv.reader(stream, delimiter=delimiter, strict=True)
        header = next(reader, [])
        missing = set(required) - set(header)
        if len(header) < 2 or missing:
            raise AssertionError(f"{name}: sarlavha yoki ustunlar yetishmaydi {sorted(missing)}")
        rows = []
        for line in reader:
            if not line:
                continue
            if len(line) != len(header) or not any(field.strip() for field in line):
                raise AssertionError(f"{name}, {reader.line_num}-qator: {len(header)} ustunli yozuv kutilgan, {len(line)} ta ustun keldi")
            rows.append(line)
    return header, rows


def check_numbers(name, index, header, row, fields):
    for field in fields:
        if field not in header:
            continue
        try:
            number = parse_amount(row[header.index(field)])
        except InvalidOperation as exc:
            raise AssertionError(f"{name}, {index}-qator: {field} son bo‘lishi kerak") from exc
        if not number.is_finite():
            raise AssertionError(f"{name}, {index}-qator: {field} chekli son bo‘lishi kerak")


def export_summary(counts, *, details, label="Eksport"):
    """Allure’da texnik eksport bilan amalda ko‘rilgan qatorlarni ajratadi."""
    allure.attach(json.dumps(counts, ensure_ascii=False, indent=2), name="Fayllardagi yozuvlar soni", attachment_type=allure.attachment_type.JSON)
    total = sum(counts[name] for name in details)
    scope = f"{total} ta operatsiya qatori" if total else "Operatsiya qatorlari yo‘q, ularning qiymatlari tekshirilmadi"
    allure.dynamic.parameter(f"{label} qamrovi", scope, excluded=True)
    with allure.step(scope):
        allure.attach(", ".join(details), name="Operatsiya fayllari", attachment_type=allure.attachment_type.TEXT)


def fill_group_template(base, name, group_name):
    base.input(label="Название", value=name)
    base.b_input(label="Продуктовое направление", value=group_name, expect_value=group_name)


def group_report_setup():
    setup = report_setup()
    required = ("product_group_name", "product_group_id", "product_type_id", "product_id", "product_id_usa", "user_id", "measure_id", "sector_id")
    missing = [key for key in required if not setup.get(key)]
    if missing:
        raise RuntimeError(f"TEST_BLOCKED: guruhli API setup kerak. Yetishmaydi: {', '.join(missing)}")
    return setup


def check_report_stock(setup, day, *, names, quantities, codes=None, amounts=None):
    """Compare the branch's two setup products by ID across warehouses and lots."""
    state = SetupState(None, setup)
    api = ExternalAPI(state)
    with closing(api.session):
        rows = balances(api, conditions=["F", "B"])
    expected, actual = {}, {}
    for contract, key in (("product", "product_id"), ("product_usa", "product_id_usa")):
        item = state.payload(contract)
        product_id = str(setup[key])
        matches = [r for r in rows if str(r["product_id"]) == product_id]
        for row in matches:
            if row["product_code"] != item["code"] or row["date"] != day.strftime("%d.%m.%Y"):
                raise AssertionError(f"{contract}: API qoldig‘i mahsulot kodi yoki hisobot sanasiga mos emas")
        expected[product_id] = {"name": item["name"], "quantity": sum(parse_amount(r["quantity"]) for r in matches)}
        actual[product_id] = {"name": names.get(product_id), "quantity": quantities.get(product_id, 0)}
        if codes is not None:
            expected[product_id]["code"] = item["code"]
            actual[product_id]["code"] = codes.get(product_id)
        if amounts is not None:
            expected[product_id]["amount"] = sum(parse_amount(r["quantity"]) * parse_amount(r["input_price"]) for r in matches)
            actual[product_id]["amount"] = amounts.get(product_id, 0)
    evidence = {"date": day, "API": expected, "export": actual}
    allure.attach(json.dumps(evidence, default=str, ensure_ascii=False, indent=2), name="API va eksport · filial qoldig‘i", attachment_type=allure.attachment_type.JSON)
    if not any(item["quantity"] for item in expected.values()) and not quantities:
        raise RuntimeError("TEST_BLOCKED: setup mahsulotlari uchun API va eksportda tekshiriladigan qoldiq yo‘q")
    for product_id, fields in expected.items():
        for field, value in fields.items():
            if actual[product_id][field] != value:
                raise AssertionError(f"{day} · {product_id} · {field}: API’da {value}, eksportda {actual[product_id][field]}")
    if set(names) != set(expected) or set(quantities) - set(expected):
        raise AssertionError("Eksportda tanlangan setup guruhidan tashqari mahsulot bor")


def check_report_activity(setup, start, end, *, sales, receipts):
    """Compare presence, not row counts. One document can have several product lines."""
    state = SetupState(None, setup)
    codes = {state.payload(key)["code"] for key in ("product", "product_usa")}
    period = {"begin_date": start.strftime("%d.%m.%Y"), "end_date": end.strftime("%d.%m.%Y")}
    api = ExternalAPI(state)
    with closing(api.session):
        documents = api.rows(orders.order_export, "order", period)
        inputs = api.rows(warehouse.input_export, "input", period)
    checks = (
        ("Sotuv", documents, "A", "delivery_date", "order_products", sales),
        ("Kirim", inputs, "C", "input_time", "input_items", receipts),
    )
    for label, rows, status, date_key, line_key, count in checks:
        matching = 0
        for row in rows:
            if row["status"] != status or not any(item["product_code"] in codes for item in row[line_key]):
                continue
            if start <= resolve_date(row[date_key][:10]) <= end:
                matching += 1
        detail = f"{label} · API’da {matching} ta hujjat, eksportda {count} ta yozuv"
        allure.dynamic.parameter(label, detail, excluded=True)
        if bool(matching) != bool(count):
            raise AssertionError(detail)
