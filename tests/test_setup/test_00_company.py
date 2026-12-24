import allure

from tests.shared.authorization import authorization
from tests.test_setup.flow_setup.flow_license import license_policy_disabled
from utils.base_pages import UI_TIMEOUT_MS
from utils.data_store import save_data
from utils.base_pages.auto_base_page import AutoBasePage

pytestmark = [allure.epic("UI setup"), allure.feature("Setup"), allure.story("Company")]

# Faqat company create/save flowiga tegishli lokal timeout: 40 minut.
COMPANY_SAVE_TIMEOUT = UI_TIMEOUT_MS

# ----------------------------------------------------------------------------------------------------------------------

def run_company(page, code):
    """Testcase: company yaratish yoki mavjud company sozlamalarini yangilash.

    1. Head profilga kirish.
    2. Company ro'yxatini ochish.
    3. Company mavjudligini code bo'yicha tekshirish.
    4. Mavjud bo'lmasa yaratish formasini ochish.
    5. Majburiy maydonlarni to'ldirish.
    6. Majburiy shablonlarni tanlash.
    7. Trade va uning modullarini yoqish.
    8. Companyni saqlash.
    9. Companyni ro'yxatda code bo'yicha tekshirish.
    10. Company viewni ochish.
    11. Security sozlamalarini qo'llash.
    12. Litsenziya siyosati o'chirilgan bo'lsa, sahifani qayta yuklab, holat saqlanganini tekshirish.
    13. Company code ni data storega saqlash.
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
        with allure.step("4 - Yangi company formasini ochish"):
            base.click(name="Создать")
            base.expect_page(heading="Компания (создание)", url="company_add")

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

        with allure.step("8 - Companyni saqlab, ro'yxatga qaytish"):
            base.click(name="Сохранить", exact=True)
            base.confirm_biruni()
            base.expect_page(heading="Компании", url="biruni/md/company_list", timeout=COMPANY_SAVE_TIMEOUT)
            # Mavjud kompaniya topilganda admin parolini almashtirishga ruxsat yo'q.
            save_data("created_company_code", company_code)

    with allure.step("9 - Company code ni ro'yxatda tekshirish"):
        base.grid_controller(search=company_code)
        base.grid(company_code, click=True)

    with allure.step("10 - Company viewni ochish"):
        base.click(name="Просмотреть")
        base.expect_page(heading="Компания (просмотр)", url="company_view")

    with allure.step("11 - Company viewda security sozlamalarini qo'llash"):
        base.click(name="Безопасность", role="tab", exact=True, root="app-company-view")
        base.choice(label="Ограничение количества одновременных сеансов", option="Отключено", root="app-company-security-form")
        if disable_policy:
            base.checkbox(label="Политика лицензирования", checked=False, root="app-company-security-form")
            base.wait_for_loader()

    if disable_policy:
        with allure.step("12 - Sahifani qayta yuklab, litsenziya siyosati o'chiq saqlanganini tekshirish"):
            company_view_url = page.url
            page.reload(wait_until="domcontentloaded")
            base.expect_page(heading="Компания (просмотр)", url=company_view_url)
            base.click(name="Безопасность", role="tab", exact=True, root="app-company-view")
            base.checkbox(label="Политика лицензирования", expect_checked=False, root="app-company-security-form")
            save_data("license_policy_disabled", True)

    with allure.step("13 - Company code ni data storega saqlash"):
        save_data("company_code", company_code)

    return company_code


@allure.title("Company yaratish")
def test_company(page, code):
    run_company(page, code)
