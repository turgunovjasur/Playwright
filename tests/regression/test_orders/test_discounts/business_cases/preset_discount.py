"""Katalogda tayyorlangan foizli skidka: aksiya tanlamasdan order round-trip."""
from decimal import Decimal

import allure
import pytest
from playwright.sync_api import expect

from tests.regression.helpers.retry.checkpoints import reuse, value, verified
from tests.regression.helpers.retry.state import RetryBlocked
from tests.regression.test_orders.helpers.discounts import (
    check_saved_amounts, open_discount_goods, parse_amount, save_discount_draft,
)
from tests.regression.test_orders.helpers.flows.mixed_units import open_saved
from tests.regression.test_orders.helpers.flows.order import (
    existing_order, open_order_summary, reopen_order_goods, save_edited_order,
)
from utils.base_pages.auto_base_page import AutoBasePage

pytestmark = [pytest.mark.regression, pytest.mark.order_positive,
              allure.epic("Regression"), allure.feature("Tayyor va qo'lda skidka"),
              allure.story("Tayyor foizli skidka")]


def run_preset_discount(case):
    """1. Xonaga biriktirilgan own 10% skidka tayyorligini tekshirish.
    2. 2 × 7 000 mahsulotli orderda tayyor −10 foiz variantini tanlash.
    3. 14 000 − 1 400 = 12 600; order-level skidka va bonus yo'q.
    4. Save/viewda ID, miqdor, narx, chegirma va jami tekshiriladi.
    5. Editni qayta ochib aynan −10% tanlovi va 12 600 jami saqlangani tekshiriladi.
    """
    margin = case.workflow.get("margin", {})
    if margin.get("status") != "passed":
        pytest.skip("BLOCKED: own 10% skidka yaratilib filial va xonaga biriktirilmagan")
    if margin.get("percent_type") != "D" or Decimal(margin["percent"]) != Decimal("10"):
        raise AssertionError("Tayyorlov aynan 10% Скидка yaratishi kerak")
    quantity, unit_price, percent = Decimal("2"), Decimal("7000"), Decimal("10")
    gross = quantity * unit_price
    discount = gross * percent / Decimal("100")
    total = gross - discount
    base = AutoBasePage(case.page)
    row = open_discount_goods(case, quantity)
    with allure.step('1 - Foiz rejimida katalogdagi tayyor −10% chegirmani tanlash'):
        toggle = row.locator('[data-smt-col-key="margin"]').get_by_role("button", name="Скидка/наценка", exact=True)
        expect(toggle.locator('svg-icon[aria-label="percent-01-icon"]')).to_be_visible()
        base.ui_select(label="Скидка/наценка", value="-10")
        case.check('Mahsulot uchun tanlangan tayyor chegirma (%)', -percent,
                   parse_amount(base.ui_select(label="Скидка/наценка", return_value=True)))
    with allure.step("2 - Yakunlash bosqichida chegirma 1 400 va jami 12 600"):
        open_order_summary(case.page, expected_total=total)
        base.input(label="Сумма скидки/наценки", expect_value=str(-discount))
        case.check("Mahsulotlar chegirmasi (so'm)", -discount,
                   parse_amount(base.input(label="Сумма скидки/наценки", return_value=True)))
    save_discount_draft(case, total)
    with allure.step('3 - Saqlangan order: 2 dona, narx 7 000, mahsulot chegirmasi −1 400, umumiy order chegirmasi 0 va jami 12 600 so‘m'):
        check_saved_amounts(case, quantity, -discount, total, 0, total)
    reopen_order_goods(case.page)
    with allure.step("4 - Qayta ochilgan orderda 2 dona va tayyor −10% tanlovi saqlangan"):
        base.input(label="Кол-во", expect_value=str(quantity))
        base.ui_select(label="Скидка/наценка", expect_value="-10")
        case.check('Qayta ochilgan tayyor chegirma (%)', -percent,
                   parse_amount(base.ui_select(label="Скидка/наценка", return_value=True)))
    with allure.step("5 - Qayta ochilgan yakuniy summa 12 600 va chegirma −1 400"):
        open_order_summary(case.page, expected_total=total)
        base.input(label="Сумма скидки/наценки", expect_value=str(-discount))
        case.check("Qayta ochilgan chegirma (so'm)", -discount,
                   parse_amount(base.input(label="Сумма скидки/наценки", return_value=True)))
        case.check("Qayta ochilgan jami (so'm)", total,
                   parse_amount(base.input(label="ИТОГО", return_value=True)))


def run_order_discount_mode_roundtrip(case):
    """N01. 1. 14 000 so‘mlik buyurtmaga 10% umumiy chegirma berib saqlash.
    2. Tahrirda foizdan summaga va yana foizga o‘tib, qiymat yozmasdan saqlash.
    3. Bo‘sh chegirma bilan saqlangan shu ID kartasida chegirma 0 va jami 14 000 ni tekshirish.
    """
    page, base = case.page, AutoBasePage(case.page)
    discount_field = "Скидка/наценка к заказу"
    toggle = page.get_by_role("button", name="Скидка/наценка", exact=True)
    percent_icon = toggle.locator('svg-icon[aria-label="percent-01-icon"]')
    amount_icon = toggle.locator('svg-icon[aria-label="bank-note-01-icon"]')
    order_id = existing_order(case)
    if not order_id:
        open_discount_goods(case, 2)
        open_order_summary(page, expected_total="14000")
        with allure.step("Butun buyurtmaga 10% chegirma berish"):
            expect(percent_icon.or_(amount_icon)).to_be_visible()
            if amount_icon.is_visible():
                base.click(locator=toggle)
            expect(percent_icon).to_be_visible()
            base.ui_select(label=discount_field, value="-10")
        order_id = save_discount_draft(case, 12600)
    case.remember_order(order_id)
    order = {"id": order_id, "reference": case.reference}

    submitted_id = value("n01_mode_edit_submitted")
    if submitted_id is not None and submitted_id != order_id:
        raise RetryBlocked("Chegirma tahriri boshqa buyurtma IDsi uchun boshlangan")
    if not reuse("n01_mode_edit_saved") and submitted_id is None:
        with allure.step("Shu qoralamani qayta ochib, boshlang‘ich chegirmani tekshirish"):
            open_saved(case, order)
            base.form_view(label="Сумма скидки/наценки на заказ", expect_value="-1400", remove_spaces=True)
        reopen_order_goods(page)
        open_order_summary(page, expected_total="12600")
        with allure.step("Chegirma qiymatini yozmasdan foizdan summaga, so‘ng foizga o‘tish"):
            base.ui_select(label=discount_field, expect_value="-10")
            expect(percent_icon).to_be_visible()
            base.click(locator=toggle)
            expect(amount_icon).to_be_visible()
            base.input(label="Сумма скидки/наценки к заказу", expect_value="0")
            base.click(locator=toggle)
            expect(percent_icon).to_be_visible()
            base.ui_select(label=discount_field, expect_value="")
            base.input(label="ИТОГО", expect_value="14000")
        value("n01_mode_edit_submitted", order_id)
        save_edited_order(page, order_id, case.reference)

    with allure.step("Aynan shu ID kartasida bo‘sh chegirma va to‘liq 14 000 so‘m"):
        open_saved(case, order)
        base.form_view(label="Сумма скидки/наценки на заказ", expect_value="0", remove_spaces=True)
        base.form_view(label="Сумма заказа", expect_value="14000", remove_spaces=True)
    reopen_order_goods(page)
    open_order_summary(page, expected_total="14000")
    with allure.step("Qayta ochilgan tahrirda umumiy chegirma tanlanmagan"):
        base.ui_select(label=discount_field, expect_value="")
    verified("n01_mode_edit_saved")
