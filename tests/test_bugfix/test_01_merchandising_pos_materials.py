"""Regression test for a fixed bug: merchandising setting is not saved when
«POS-материалы» is switched on for the first time in an existing setting.

Fix: greenwhite/trade-angular#694. The edit model returns an empty
``separate_kind`` for a module the setting does not have yet, and the form sent
that empty value to a not-null column. A new setting never had this problem, so
the test must edit an existing setting that has no «POS-материалы» module.

The assortment and the initial setting are prepared through the same endpoints
the forms use. Only the edit under test is done in the browser. Both records are
unique to this test and are removed in finally.
"""

import re
from contextlib import closing
from urllib.parse import unquote, urlsplit
from uuid import uuid4

import allure
import pytest
from playwright.sync_api import expect

from tests.api.core.client import positive_id, require_fields
from tests.api.core.state import SetupState
from tests.shared.authorization import authorization
from tests.shared.list_search import find_list_record
from tests.shared.navigation import open_form_from_list
from utils.base_pages.auto_base_page import AutoBasePage
from utils.data_store import data_file, load_data_file

pytestmark = [
    pytest.mark.ui_group("BugFix", independent=True),
    allure.epic("Bug fixes"),
    allure.feature("Tuzatilgan xatolar"),
    allure.story("Мерчандайзинг"),
]

SETTING_LIST = "trade/tmcgf/setting_list"
ASSORTMENT_LIST = "trade/tmcg/assortment_list"
EDIT_URL = re.compile(r"/a2/trade/tmcgf/setting(?:\+|%2B)edit", re.IGNORECASE)
EDIT_HEADING = "Настройка мерчандайзинга (изменение)"
LIST_HEADING = "Настройки мерчандайзинга"
POS_MODULE = "POS-материалы"
POS_SCORE = "5"


def _create_assortment(api, state, name):
    api.call("trade/tmcg/assortment+add:save",
             {"name": name, "state": "A", "product_id": [state["product_id"]], "competitor_id": []})
    row = api.one(f"{ASSORTMENT_LIST}:table", ["assortment_id", "name"], filters=["name", "=", name])
    return positive_id(row["assortment_id"])


def _create_setting(api, state, name, assortment_id):
    """Create a setting that has only the «Ассортимент» module."""
    person_types = api.table("trade/tmcgf/setting+add:person_types", ["person_type_id", "name"], data={})
    if not person_types:
        raise AssertionError("«Подтип характеристики» uchun faol variant topilmadi")
    api.call("trade/tmcgf/setting+add:save", {
        "name": name,
        "person_type_id": person_types[0]["person_type_id"],
        "calc_method": "S",
        "require_status": "N",
        "state": "A",
        "is_skip_planogram": "N",
        "is_skip_shelf_share": "N",
        "is_skip_shelf_price": "N",
        "room_id": [state["room_id"]],
        "m_assortment": {
            "score": "10",
            "separate_kind": "A",
            "assortments": [{"assortment_id": assortment_id, "score": "10", "plan_value": "1",
                             "allow_overfulfillment": "N"}],
        },
    })
    row = api.one(f"{SETTING_LIST}:table", ["setting_id", "name"], filters=["name", "=", name])
    return positive_id(row["setting_id"])


def _open_setting(page, base, name):
    if find_list_record(base, "setting_list", "name", name) is None:
        raise AssertionError(f"Ro‘yxatda sozlama topilmadi: {name}")
    base.grid(name, click=True)
    open_form_from_list(page, heading=EDIT_HEADING, url=EDIT_URL, button="Настройка")
    base.input(label="Название", expect_value=name)


def _module_row(page, title):
    """The module title is a readonly input value, so a label lookup cannot find its switch."""
    switches = page.locator("main").locator("smt-switch").filter(visible=True)
    # Main-information switch + five modules: wait for the whole card.
    expect(switches).to_have_count(6)
    for index in range(1, 6):
        row = switches.nth(index).locator("xpath=ancestor::div[.//smt-input][1]")
        if row.locator("smt-input input").first.input_value() == title:
            return row
    raise AssertionError(f"Modul topilmadi: {title}")


def run_merchandising_pos_materials(page, code):
    """1. Prepare an assortment and a setting with only the assortment module.
    2. Open the merchandising setting list.
    3. Open the setting and check that POS-materials is off.
    4. Switch POS-materials on and enter its score.
    5. Save: require a successful response, no error dialog and return to the list.
    6. Reopen the setting and check that the switch and the score are kept.
    7. Check the stored module through the edit model.
    8. Remove only this test's setting and assortment, including after a failure.
    """
    base = AutoBasePage(page)
    suffix = f"{code}_{uuid4().hex[:6]}"
    setting_name = f"merch-pw{suffix}"
    setting_id = assortment_id = None
    failure = None

    with closing(SetupState(data_file(), load_data_file())) as state:
        api = state.admin()
        try:
            with allure.step("1 - Assortiment va faqat «Ассортимент» moduli bor sozlamani tayyorlash"):
                assortment_id = _create_assortment(api, state, f"assortment-pw{suffix}")
                setting_id = _create_setting(api, state, setting_name, assortment_id)
                require_fields(api.model("trade/tmcgf/setting+edit", setting_id=setting_id),
                               is_m_assortment_exists="Y", is_m_display_exists="N")

            with allure.step("2 - Merchandayzing sozlamalari ro‘yxatini ochish"):
                base.navigate_to(tab="Торговый маркетинг", name=LIST_HEADING)
                base.expect_page(heading=LIST_HEADING, url=SETTING_LIST)

            with allure.step("3 - Sozlamani ochish, «POS-материалы» o‘chiq"):
                _open_setting(page, base, setting_name)
                row = _module_row(page, POS_MODULE)
                base.checkbox(locator=row.get_by_role("switch"), expect_checked=False)

            with allure.step("4 - «POS-материалы»ni birinchi marta yoqish va ballini kiritish"):
                base.checkbox(locator=row.get_by_role("switch"), checked=True)
                base.input(locator=row.locator("smt-input input").nth(1), value=POS_SCORE, press_tab=True)

            with allure.step("5 - Saqlash xatosiz o‘tadi va ro‘yxatga qaytadi"):
                with page.expect_response(
                    lambda response: unquote(urlsplit(response.url).path).endswith("trade/tmcgf/setting+edit:save")
                ) as pending:
                    base.click(name="Сохранить", exact=True)
                response = pending.value
                response.finished()
                if not response.ok:
                    raise AssertionError(f"Sozlama saqlanmadi: HTTP {response.status}")
                base.expect_page(heading=LIST_HEADING, url=SETTING_LIST)

            with allure.step("6 - Qayta ochilganda «POS-материалы» yoqilgan va balli saqlangan"):
                _open_setting(page, base, setting_name)
                row = _module_row(page, POS_MODULE)
                base.checkbox(locator=row.get_by_role("switch"), expect_checked=True)
                base.input(locator=row.locator("smt-input input").nth(1), expect_value=POS_SCORE)

            with allure.step("7 - Serverda saqlangan modulni tekshirish"):
                saved = api.model("trade/tmcgf/setting+edit", setting_id=setting_id)
                require_fields(saved, is_m_assortment_exists="Y", is_m_display_exists="Y")
                require_fields(saved["m_display"], score=POS_SCORE, separate_kind="N")
        except Exception as exc:
            failure = exc
            raise
        finally:
            try:
                with allure.step("8 - Faqat shu test yaratgan sozlama va assortimentni o‘chirish"):
                    if setting_id:
                        api.call(f"{SETTING_LIST}$delete", {"setting_id": [setting_id]})
                    if assortment_id:
                        api.call(f"{ASSORTMENT_LIST}$delete", {"assortment_id": [assortment_id]})
            except Exception as cleanup_error:
                if failure is None:
                    raise
                failure.add_note(f"Cleanup also failed: {cleanup_error}")


@allure.title("Мерчандайзинг: mavjud sozlamada «POS-материалы» birinchi marta yoqilganda saqlanadi")
def test_merchandising_pos_materials(page, code):
    authorization(page, who="admin")
    AutoBasePage(page).switch_filial(name=f"filial-pw{code}")
    run_merchandising_pos_materials(page, code)
