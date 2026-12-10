"""Qaytarish ssenariylari uchun faol sabab tayyorlash."""
import re

import allure

from tests.regression.test_orders.helpers.navigation import OrderPage
from tests.shared.list_search import find_list_record
from tests.shared.navigation import open_form_from_list


def run_prepare_reason(case):
    """1. Qaytarish sabablarini ochish.
    2. Faqat shu runner uchun aktiv sabab yaratish.
    3. Own nom va kod bilan saqlangan qatorni tasdiqlash.
    """
    page, base = case.page, OrderPage(case.page)
    reason = {"name": f"QA_RETURN_{case.reference}", "code": f"RET_{case.reference}"}
    with allure.step("1 - Qaytarish ro'yxatini ochish"):
        base.navigate_to(tab="Продажа", name="Возвраты")
        base.expect_page(heading="Возвраты", url="return_list")
    with allure.step("2 - Qaytarish sabablari katalogini ochish"):
        base.page_link(name="Причины возврата")
        base.expect_page(heading="Причины возврата", url="return_reason_list")
        from tests.regression.helpers.retry.reconcile import is_retry, ui_row, allow_absent_ui_write
        existing = find_list_record(base, "return_reason_list", "name", reason["name"])
        if existing is None and is_retry():
            existing = ui_row(page, "anor/mdeal/return/return_reason_list:table", ["reason_id", "name"], "name", reason["name"])
    with allure.step('3 - Qaytarish sababini mavjudidan olish yoki yo‘q bo‘lsa yaratish'):
        case.workflow["return_reason"] = {**reason, "state": "pending"}
        case.checkpoint()
        if not existing:
            allow_absent_ui_write("anor/mdeal/return/return_reason+add$save", identity={"name": reason["name"]})
            open_form_from_list(base.page, heading="Причина возврата (создание)", url=re.compile(r"return_reason(?:\+|%2[bB])add"))
            base.input(label="Название", value=reason["name"])
            base.input(label="Код", value=reason["code"])
            base.checkbox(label="Активный", checked=True)
            base.click(name="Сохранить", exact=True)
            base.expect_page(heading="Причины возврата", url="return_reason_list")
        base.grid_controller(search=reason["name"])
        row = base.grid(reason["name"])
        base.text(reason["code"], root=row)
        case.workflow["return_reason"].update(state="saved", source=page.url)
        case.checkpoint()
