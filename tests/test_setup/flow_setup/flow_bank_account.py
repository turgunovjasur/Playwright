"""Legal person account editor shared by setup and consignment."""
import allure
from playwright.sync_api import expect

from tests.api.helpers.bank_account import BANK_CODE


def add_settlement_account(page, base, *, name, number):
    """Fill the open settlement tab without saving the parent legal person."""
    with allure.step("So‘mdagi hisob raqamini qo‘shish"):
        base.click(name="Создать", exact=True, root=page.locator("main:visible").last)
        base.expect_page(heading="Создание расчетного счета")  # navigation: same-url - account modal
        modal = page.get_by_role("heading", name="Создание расчетного счета", exact=True).locator(
            "xpath=ancestor::*[.//button[normalize-space(.)='Создать и закрыть']][1]")
        expect(modal).to_have_count(1)
        base.input(label="Название счета", value=name, root=modal)
        base.input(label="Расчетный счет", value=number, root=modal)
        bank_name = base.b_input(
            label="Банк", search_text=BANK_CODE, option_contains=BANK_CODE, return_value=True, root=modal,
        )
        base.input(label="МФО", expect_value=BANK_CODE, root=modal)
        uzs = "Узбекский сум"
        if not base.b_input(label="Валюта", return_value=True, root=modal).strip():
            with allure.step("Bo‘sh valyuta maydonida so‘mni tanlash"):
                base.b_input(label="Валюта", value=uzs, root=modal)
        base.b_input(label="Валюта", expect_value=uzs, root=modal)
        base.click(name="Создать и закрыть", exact=True, root=modal)
        expect(modal).to_be_hidden()
        if not bank_name or not bank_name.strip():
            raise AssertionError("MFO bo‘yicha tanlangan bank nomi aniqlanmadi")
        return bank_name
