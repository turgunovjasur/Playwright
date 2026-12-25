import allure

from tests.api.core.client import positive_id
from tests.runners.helpers.retry.reconcile import endpoint_path, one_row, query_payload
from tests.shared.authorization import authorization
from tests.shared.ui_read import read_ui_json, ui_session
from tests.test_setup.flow_setup.flow_license import license_policy_disabled
from utils.base_pages import UI_TIMEOUT_MS
from utils.data_store import save_data
from utils.base_pages.auto_base_page import AutoBasePage

pytestmark = [allure.epic("UI setup"), allure.feature("Setup"), allure.story("Company")]

COMPANY_SAVE_TIMEOUT = UI_TIMEOUT_MS


def _company_audit_row(page, session, endpoint, table, columns, key, value):
    """Head tarixidan jadval va aniq ID bo‘yicha bitta yozuvni olish."""
    query = query_payload(columns, key, value)
    query["d"] = {}
    query["p"]["filter"] = ["and", [["table_name", "=", table], query["p"]["filter"]]]
    result = read_ui_json(page, session, endpoint, query)
    return one_row(result, columns, key, value)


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
    13. Litsenziya siyosati o'chirilgan bo'lsa, sahifani qayta yuklab, holat saqlanganini tekshirish.
    14. Company code ni data storega saqlash.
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
        base.click(name="Просмотреть")
        base.expect_page(heading="Компания (просмотр)", url="company_view")

    if not company_exists:
        with allure.step(f"11 - {company_code} yaratilganida «Аудит компании» yoqilganini tekshirish"):
            with page.expect_response(
                lambda r: endpoint_path(r.url) == "biruni/md/company_view:table_audit",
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

    if disable_policy:
        with allure.step("13 - Sahifani qayta yuklab, litsenziya siyosati o'chiq saqlanganini tekshirish"):
            company_view_url = page.url
            page.reload(wait_until="domcontentloaded")
            base.expect_page(heading="Компания (просмотр)", url=company_view_url)
            base.click(name="Безопасность", role="tab", exact=True, root="app-company-view")
            base.checkbox(label="Политика лицензирования", expect_checked=False, root="app-company-security-form")
            save_data("license_policy_disabled", True)

    with allure.step("14 - Company code ni data storega saqlash"):
        save_data("company_code", company_code)

    return company_code


@allure.title("Company yaratish")
def test_company(page, code):
    run_company(page, code)
