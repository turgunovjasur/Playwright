from contextlib import contextmanager

import allure

from tests.api.core.client import positive_id
from tests.runners.helpers.retry.reconcile import endpoint_path, one_row, query_payload
from tests.shared.authorization import authorization
from tests.shared.order_import import DATED_IMPORT, DATED_IMPORT_TITLE
from tests.shared.ui_read import read_ui_json, ui_session
from tests.test_setup.flow_setup.flow_license import license_policy_disabled
from utils.base_pages import ROLE_FORMS_GRANT_TIMEOUT_MS, UI_TIMEOUT_MS
from utils.base_pages.auto_base_page import AutoBasePage
from utils.data_store import save_data
from utils.helper_utils import query_int_from_url

pytestmark = [allure.epic("UI setup"), allure.feature("Setup"), allure.story("Company")]

COMPANY_SAVE_TIMEOUT = UI_TIMEOUT_MS
COMPANY_VIEW = "biruni/md/company_view"
IMPORT_FORM = "/" + DATED_IMPORT


def _company_audit_row(page, session, endpoint, table, columns, key, value):
    """Head tarixidan jadval va aniq ID bo‘yicha bitta yozuvni olish."""
    query = query_payload(columns, key, value)
    query["d"] = {}
    query["p"]["filter"] = ["and", [["table_name", "=", table], query["p"]["filter"]]]
    result = read_ui_json(page, session, endpoint, query)
    return one_row(result, columns, key, value)


@contextmanager
def _access_request(base, company_id, action, *, timeout=UI_TIMEOUT_MS):
    """Wait for the access action in the selected Head company before continuing."""
    with base.page.expect_response(
        lambda r: r.request.method == "POST" and endpoint_path(r.url) == f"{COMPANY_VIEW}:{action}",
        timeout=timeout,
    ) as pending:
        yield pending
    response = pending.value
    response.finished()
    if not response.ok:
        raise AssertionError(f"«Дополнительный доступ» amali bajarilmadi ({action}, HTTP {response.status})")
    if str(response.request.post_data_json.get("company_id")) != company_id:
        raise AssertionError(f"«Дополнительный доступ» so‘rovida kompaniya mos kelmadi ({action})")
    base.wait_for_loader()


def _additional_access(base, company_id):
    """Read all additional grants, including those outside the visible grid page."""
    with _access_request(base, company_id, "get_private") as loaded:
        base.tab(name="Продукты", root="app-company-view")
        base.tab(name="Дополнительный доступ", root="app-company-view")
    response = loaded.value
    rows = response.json()
    if not isinstance(rows, list) or any(not isinstance(row, list) or len(row) != 4 for row in rows):
        raise AssertionError("Head qo‘shimcha ruxsatlar ro‘yxatini kutilgan shaklda qaytarmadi")
    return ui_session(response.request), {(kind, route) for kind, _, route, _ in rows}


def _enable_dated_import(base, company_id, session):
    """The picker attaches immediately, so check the exact form before selecting it."""
    page = base.page
    columns = ["form_name", "form", "code", "access_position_name"]
    query = query_payload(columns, "form_name", DATED_IMPORT_TITLE)
    options = read_ui_json(page, session, COMPANY_VIEW + ":privates", query)
    option = one_row(options, columns, "form_name", DATED_IMPORT_TITLE)
    if not option or option["form"] != IMPORT_FORM or option["access_position_name"] != "Форма":
        raise AssertionError(f"Head’da «{DATED_IMPORT_TITLE}» uchun {IMPORT_FORM} topilmadi. Ruxsat o‘zgartirilmadi.")

    with _access_request(base, company_id, "attach_private") as attached:
        # This picker shows the selected form in the grid and clears its chips.
        base.multiselect(placeholder="Выберите...", value=DATED_IMPORT_TITLE, expect_value=(), root="app-company-view")
    if attached.value.request.post_data_json.get("form") != IMPORT_FORM:
        raise AssertionError(f"«{DATED_IMPORT_TITLE}» o‘rniga boshqa forma tanlandi. «Сгенерировать доступ» bosilmadi.")
    with _access_request(base, company_id, "gen_company_forms", timeout=ROLE_FORMS_GRANT_TIMEOUT_MS):
        base.click(name="Сгенерировать доступ", exact=True, root="app-company-view")


def run_company(page, code):
    """Testcase: company yaratish yoki mavjud company sozlamalarini yangilash.

    1. Head profilga kirish.
    2. Company ro'yxatini ochish.
    3. Company mavjudligini code bo'yicha tekshirish.
    4. Yaratish formasida «Вести историю изменений» avtomatik belgilanganini tekshirish.
    5. Majburiy maydonlarni to'ldirish.
    6. Majburiy shablonlarni tanlash.
    7. Trade va uning modullarini yoqish.
    8. Kompaniyani saqlash va audit yoqilgan holda yuborilganini tekshirish.
    9. Companyni ro'yxatda code bo'yicha tekshirish.
    10. Company viewni ochish.
    11. Yangi kompaniyada aynan yaratish amalida audit yoqilganini tekshirish.
    12. Security sozlamalarini qo'llash.
    13. «Импорт по датам» ruxsatini tekshirish va yetishmasa biriktirish.
    14. O‘zgarishlardan keyin kompaniyani qayta ochish va litsenziya siyosatini tekshirish.
    15. «Дополнительный доступ» jadvalida saqlangan formani tekshirish.
    16. Company code ni data storega saqlash.
    """
    base = AutoBasePage(page)
    company_code = f"autotest{code}".lower()
    disable_policy = license_policy_disabled()

    with allure.step("1 - admin head profilga kirish"):
        authorization(page, who="head")

    with allure.step("2 - Company ro'yxatiga o'tish"):
        base.switch_filial(name="Администрирование")
        base.navigate_to(tab="Главное", name="Компании")
        base.expect_page(heading="Компании", url="biruni/md/company_list")

    with allure.step("3 - Company mavjudligini code bo'yicha tekshirish"):
        base.grid_controller(search=company_code)
        company_exists = base.grid(company_code, return_bool=True)

    if not company_exists:
        with allure.step("4 - Yangi kompaniyada «Вести историю изменений» avtomatik belgilanganini tekshirish"):
            base.click(name="Создать")
            base.expect_page(heading="Компания (создание)", url="company_add")
            base.checkbox(label="Вести историю изменений", expect_checked=True)

        with allure.step("5 - Majburiy maydonlarni to'ldirish"):
            base.input(label="Код сервера", value=company_code)
            base.input(label="Название", value=f"Autotest company {code}")
            base.b_input(label="Язык", expect_value="Русский")

        with allure.step("6 - Majburiy shablonlarni tanlash"):
            base.b_input(label="Маркировка", value="UZ Marking")
            base.b_input(label="План счетов", value="UZ COA")
            base.b_input(label="Банки", value="UZ BANK")

        with allure.step("7 - Trade va modullarni yoqish"):
            root = "app-project-module"
            trade_modules = (
                "Call center",
                "Equipment",
                "Finance - Main",
                "Finance - Advanced",
                "HR and Payroll",
                "Image Recognition",
                "Main",
                "Manufacturing",
                "Marking",
                "Sales - Main",
                "Sales - Advanced",
                "Store",
                "Telegram",
                "Trade Marketing",
                "Uzbekistan Module",
                "Warehouse - Main",
                "Warehouse - Advanced",
            )
            base.checkbox(label="trade", checked=True, root=root)
            for module in trade_modules:
                base.checkbox(label=module, checked=True, root=root)
            for module in trade_modules:
                base.checkbox(label=module, expect_checked=True, root=root)

        with allure.step("8 - Kompaniya audit yoqilgan holda saqlanishini tekshirish"):
            with page.expect_response(
                lambda r: r.request.method == "POST" and endpoint_path(r.url) == "biruni/md/company_add$save",
                timeout=COMPANY_SAVE_TIMEOUT,
            ) as saved:
                base.click(name="Сохранить", exact=True)
                base.confirm_biruni()
            response = saved.value
            if not response.ok:
                raise AssertionError(f"{company_code} saqlanmadi (HTTP {response.status})")
            sent = response.request.post_data_json or {}
            if sent.get("code") != company_code:
                raise AssertionError(f"Head’ga yuborilgan kompaniya kodi {company_code} bilan mos kelmadi")
            if sent.get("audit_start") != "Y":
                raise AssertionError(f"{company_code} uchun «Вести историю изменений» belgisi serverga yuborilmadi")
            base.expect_page(heading="Компании", url="biruni/md/company_list", timeout=COMPANY_SAVE_TIMEOUT)
            # Mavjud kompaniya topilganda admin parolini almashtirishga ruxsat yo'q.
            save_data("created_company_code", company_code)

    with allure.step("9 - Company code ni ro'yxatda tekshirish"):
        base.grid_controller(search=company_code)
        base.grid(company_code, click=True)

    with allure.step("10 - Company viewni ochish"):
        with page.expect_response(
            lambda r: endpoint_path(r.url) == COMPANY_VIEW + ":model", timeout=UI_TIMEOUT_MS,
        ) as opened:
            base.click(name="Просмотреть")
        base.expect_page(heading="Компания (просмотр)", url="company_view")
        company_view_url = page.url
        company_id = str(query_int_from_url(company_view_url, "company_id"))
        company = opened.value.json()[2]
        if company.get("code") != company_code or str(company.get("company_id")) != company_id:
            raise AssertionError(f"Head’da tanlangan kompaniya {company_code} bilan mos kelmadi")

    if not company_exists:
        with allure.step(f"11 - {company_code} yaratilganida «Аудит компании» yoqilganini tekshirish"):
            with page.expect_response(
                lambda r: endpoint_path(r.url) == COMPANY_VIEW + ":table_audit",
                timeout=UI_TIMEOUT_MS,
            ) as history:
                base.tab(name="Аудит", root="app-company-view")
            response = history.value
            if not response.ok:
                raise AssertionError(f"{company_code} tarixi ochilmadi (HTTP {response.status})")
            base.wait_for_loader()
            base.grid(company_code, "Добавлен")
            request = response.request
            columns = request.post_data_json["p"]["column"]
            created = one_row(response.json(), columns, "code", company_code)
            if not created or created["t_event_name"] != "Добавлен":
                raise AssertionError(f"{company_code} uchun «Аудит → Добавлен» yozuvi topilmadi")

            # «Аудит»da amal raqami ko‘rinmaydi. Ikki tarixni serverdagi ID orqali bog‘laymiz.
            session = ui_session(request)
            audit_id = positive_id(created["t_audit_id"])
            company_event = _company_audit_row(
                page, session, "biruni/md/audit_list:table", "MD_COMPANIES",
                ["audit_id", "context_id"], "audit_id", audit_id,
            )
            if not company_event:
                raise AssertionError(f"Head tarixida {company_code} yaratilgan amal topilmadi (ИД Аудита {audit_id})")
            context_id = positive_id(company_event["context_id"])
            setting = _company_audit_row(
                page, session, "biruni/md/company_audit_info_audit:table", "MD_COMPANY_AUDIT_INFOS",
                ["t_context_id", "table_name", "started_name", "t_event_name"], "t_context_id", context_id,
            )
            if not setting:
                raise AssertionError(f"{company_code} yaratilganda «Аудит компании» yozuvi tushmadi (amal {context_id})")
            if (setting["table_name"], setting["t_event_name"], setting["started_name"]) != (
                "MD_COMPANY_AUDIT_INFOS", "Добавлен", "Да",
            ):
                raise AssertionError(
                    f"{company_code} uchun «Аудит компании → Добавлен → Да» kutilgan. "
                    f"Amal {context_id} da «{setting['t_event_name']} → {setting['started_name']}» ko‘rindi"
                )
            allure.attach(
                f"{company_code} · ИД Аудита {audit_id} · amal {context_id} · Аудит компании → Да",
                name="Head’da avtomatik yoqilgan audit", attachment_type=allure.attachment_type.TEXT,
            )

    with allure.step("12 - Company viewda security sozlamalarini qo'llash"):
        base.click(name="Безопасность", role="tab", exact=True, root="app-company-view")
        base.choice(label="Ограничение количества одновременных сеансов", option="Отключено", root="app-company-security-form")
        if disable_policy:
            base.checkbox(label="Политика лицензирования", checked=False, root="app-company-security-form")
            base.wait_for_loader()

    with allure.step(f"13 - {company_code} uchun «Импорт по датам» ruxsatini tekshirish"):
        expected = ("Форма", IMPORT_FORM)
        session, grants = _additional_access(base, company_id)
        missing = expected not in grants
        if missing:
            with allure.step(f"«{DATED_IMPORT_TITLE}»ni biriktirib, «Сгенерировать доступ»ni bosish"):
                _enable_dated_import(base, company_id, session)

    if disable_policy or missing:
        with allure.step("14 - Kompaniyani qayta ochib, sozlamalar saqlanganini tekshirish"):
            page.reload(wait_until="domcontentloaded")
            base.expect_page(heading="Компания (просмотр)", url=company_view_url)
            if disable_policy:
                base.click(name="Безопасность", role="tab", exact=True, root="app-company-view")
                base.checkbox(label="Политика лицензирования", expect_checked=False, root="app-company-security-form")
                save_data("license_policy_disabled", True)

    with allure.step("15 - «Дополнительный доступ»da saqlangan formani tekshirish"):
        if disable_policy or missing:
            _, grants = _additional_access(base, company_id)
        if expected not in grants:
            raise AssertionError(f"{company_code} uchun «{DATED_IMPORT_TITLE}» ruxsati saqlanmadi")
        base.grid_controller(search=DATED_IMPORT_TITLE, root="app-company-view")
        base.grid(DATED_IMPORT_TITLE, "Форма")

    with allure.step("16 - Company code ni data storega saqlash"):
        save_data("company_code", company_code)

    return company_code


@allure.title("Company yaratish")
def test_company(page, code):
    run_company(page, code)
