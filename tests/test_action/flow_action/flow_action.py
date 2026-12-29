"""Aksiya testlarida formani ochish va asosiy maydonlarni to‘ldirish."""

import re
from urllib.parse import unquote, urlsplit

import allure
from playwright.sync_api import expect

from tests.shared.list_search import find_list_record
from utils.base_pages.auto_base_page import AutoBasePage


def open_action_list(page):
    """Aksiyalar ro'yxatini ochadi."""
    base = AutoBasePage(page)
    with allure.step("Aksiyalar ro'yxatini ochish"):
        base.navigate_to(tab="Справочники", name="Акции")
        base.expect_page(heading="Акции", url="anor/mcg/action_list")


def open_action_create(page):
    base = AutoBasePage(page)
    with allure.step("Yangi aksiya formasini ochish"):
        base.click(name="Создать", exact=True)
        base.expect_page(heading="Акция (создание)", url=re.compile(r"anor/mcg/action(?:\+|%2[bB])add(?:[?#]|$)"))


def fill_action_scope(page, *, name, action_code, room, price_type, start_date, end_date):
    """Besh aksiya uchun umumiy qo'llanish doirasini to'ldiradi."""
    base = AutoBasePage(page)
    with allure.step("Aksiya rekvizitlari va qo'llanish doirasini to'ldirish"):
        base.input(label="Название", value=name)
        base.input(label="Код акции", value=action_code)
        base.input(label="Дата начала", value=start_date)
        base.input(label="Срок действия", value=end_date)
        base.multiselect(label="Рабочие зоны", value=room)
        base.b_input(label="Бонусный склад", value="Основной склад")
        base.multiselect(label="Тип цены", value=price_type)
        base.ui_select(label="Статус", value="Активный")
        base.ui_select(label="Обязательная", value="Нет")
        base.ui_select(label="Бонусы за заказ", value="Множественный")
        base.ui_select(label="Ограничение по количеству заказов", expect_value="Нет")
        base.ui_select(label="Ограничения по времени", expect_value="Нет")
        base.ui_select(label="Кумулятивная акция", expect_value="Нет")
        base.ui_select(label="Установить лимит бонусов", expect_value="Нет")
        base.ui_select(label="Рассчитать уровень скидки", expect_value="1")


def select_action_product(page, *, product_name, index):
    """Shart yoki bonusga mahsulot qo'shib, qayta ochilgan qidiruvni yopadi."""
    base = AutoBasePage(page)
    def selection_refreshed(request):
        if request.method != "POST" or not unquote(urlsplit(request.url).path).endswith("/action+add:products"):
            return False
        payload = request.post_data_json or {}
        # Selection refreshes the lookup with the chosen product excluded.
        # The search text may remain and the number of refreshes is not fixed.
        return bool(payload.get("d", {}).get("product_id"))

    with allure.step(f"Aksiya mahsulotini tanlash: {product_name}"):
        # Wait for the selection refresh before dismissing the reopened menu.
        with page.expect_event("requestfinished", predicate=selection_refreshed):
            base.b_input(
                placeholder="Поиск...", value=product_name, index=index, stop_after_select=True,
            )
        # Product lookup reopens without a backdrop; dismiss it outside the search.
        base.click(name=re.compile(r"^Уровень\s+1$"), role="heading")
        expect(page.locator(".cdk-overlay-container smt-select-dropdown:visible")).to_have_count(0)
        base.text(product_name)


def _fill_rule(page, product, rule_kind, threshold):
    base = AutoBasePage(page)
    with allure.step(f"4 - {rule_kind} shart va {threshold} chegarasini belgilash"):
        base.checkbox(label="Ассортимент", expect_checked=False)
        base.ui_select(label="Тип условия", value=rule_kind)
        select_action_product(page, product_name=product, index=0)
        if rule_kind == "Циклично":
            base.input(label="Значение", value=threshold)
        else:
            base.input(label="Мин. значение", value=threshold)
            base.input(label="Макс. значение", expect_value="")
        base.input(label="МТКП", value="1")


def _fill_reward(page, product, rule_kind, threshold, bonus_kind, bonus_value):
    base = AutoBasePage(page)
    with allure.step(f"5 - {bonus_kind} miqdorini belgilash ({bonus_value})"):
        if rule_kind == "Циклично":
            base.ui_select(label="Тип бонуса", expect_value=bonus_kind)
        else:
            base.ui_select(label="Тип бонуса", value=bonus_kind)
        select_action_product(page, product_name=product, index=1)
        if bonus_kind == "Скидка":
            base.input(label="Значение (%)", value=bonus_value)
        else:
            base.input(label="Значение", index=1 if rule_kind == "Циклично" else 0, value=bonus_value)
        base.ui_select(label="Тип условия", expect_value=rule_kind)
        base.input(label="Значение" if rule_kind == "Циклично" else "Мин. значение", expect_value=threshold)


def ensure_action(page, *, code, action_name, action_code, calc_kind, rule_kind, threshold, bonus_kind, bonus_value):
    """Reuse an existing action with its persisted dates or create it once."""
    base = AutoBasePage(page)
    product_name = f"product-pw{code}"
    room_name = f"room-pw{code}"
    price_type_name = f"Price Type UZB-pw{code}"
    start_date = base.date()
    end_date = base.date(days=30)

    open_action_list(page)
    existing = find_list_record(base, "action_list", "name", action_name)
    if existing is None:
        with allure.step("1 - Aksiya yaratish formasini ochish"):
            open_action_create(page)

        with allure.step("2 - Aksiyaning asosiy ma'lumotlarini to'ldirish"):
            fill_action_scope(page, name=action_name, action_code=action_code, room=room_name, price_type=price_type_name, start_date=start_date, end_date=end_date)
            base.ui_select(label="Тип акции", value=calc_kind)

        with allure.step("3 - Shartlar bosqichiga o'tish"):
            base.click(name="Далее", exact=True)
            base.expect_page(heading="Условия", url=re.compile(r"anor/mcg/action(?:\+|%2[bB])add(?:[?#]|$)"))
            base.ui_select(label="Тип условия", expect_value="Обычный")

        _fill_rule(page, product_name, rule_kind, threshold)
        _fill_reward(page, product_name, rule_kind, threshold, bonus_kind, bonus_value)

        with allure.step("6 - Aksiyani saqlash va ro'yxatga qaytish"):
            base.click(name="Завершить", exact=True)
            base.confirm_biruni("Сохранить?")
            base.expect_page(heading="Акции", url="anor/mcg/action_list")
    else:
        start_date, end_date = existing["start_date"], existing["end_date"]

    with allure.step("7 - ID ustuni va saqlangan aksiya qiymatlarini tekshirish"):
        action_id_index = base.grid_setting(menu_name="Настройка таблицы", field_name="ИД", search_name="Название")
        base.grid_controller(search=action_name)
        action_row = base.grid(action_name, calc_kind, start_date, end_date, "Активный")
        action_id = int(base.grid_cell(action_row, action_id_index, return_value=True).strip())
        if action_id <= 0:
            raise AssertionError("Saqlangan aksiya IDsi musbat integer bo'lishi kerak")
    return {
        "action_id": action_id, "name": action_name, "code": action_code,
        "calc_kind": calc_kind, "rule_kind": rule_kind, "threshold": threshold,
        "bonus_kind": bonus_kind, "bonus_value": bonus_value,
        "product_name": product_name, "room_name": room_name, "price_type_name": price_type_name,
        "start_date": start_date, "end_date": end_date,
    }
