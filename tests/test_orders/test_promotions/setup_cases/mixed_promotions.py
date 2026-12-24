"""Majburiy bonus + ixtiyoriy skidka: faqat shu guruhga tegishli API tayyorlovlar."""
from copy import deepcopy
import json
from tests.test_orders.helpers.preparations.promotion_prices import (
    create_promotion_price,
    prepare_reward,
    prices_after_update,
    read_room_payments,
    save_action,
    set_product_price,
    verify_action,
    verify_promotion_price,
)
from tests.runners.helpers.retry.state import stable_uuid as uuid4

import allure
import pytest

from tests.api.core.client import APIError
from tests.api.helpers.prices import prices_by_card, room_price_ids
from tests.test_orders.helpers.preparations.resources import resource_ready, resource_status
from tests.test_orders.helpers.auth_recovery import ModuleSetupState

pytestmark = [pytest.mark.orders, pytest.mark.order_positive,
              allure.feature("Majburiy va ixtiyoriy aksiyalar birga")]


def _persist(data, directory):
    path = directory / "mixed-promotions-setup.json"
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def run_prepare_price(baseline, data, directory):
    """1. Mavjud narxlar, room bog‘lanishlari va bank paymentni o‘qish.
    2. Guruh uchun yangi UZS narx turini yaratish va 7 000 belgilash.
    3. Saqlangan yangi narx, room membership va oldingi qiymatlarni tekshirish.
    """
    data.update(status="process", run_id=uuid4("mixed_promotions_setup").hex[:12], prices={}, payments={},
                unit_price="7000", url=baseline["url"], filial_id=str(baseline["filial_id"]),
                retention="retained")
    resource_status(data, "price", "process")
    state = ModuleSetupState(directory / "state.json", deepcopy(baseline))
    try:
        api = state.user()
        with allure.step("1 - Mavjud narxlar va roomdagi bank to‘lov turini tekshirish"):
            data["payments"] = read_room_payments(api, baseline["room_id"], {"bank": "Перечисление"})
            before = prices_by_card(api, baseline["product_id"])
            before_ids = room_price_ids(api, baseline["room_id"])
            _persist(data, directory)
        with allure.step("2 - Faqat shu guruh uchun UZS narx turi va 7 000 so‘m narx"):
            name = f"Order mixed UZS-pw{state.code}-{data['run_id']}"
            price = create_promotion_price(
                api, state, name=name, code=f"mixed-{data['run_id']}", unit_price=7000,
            )
            identity = price["id"]
            data["prices"]["mixed"] = price
            _persist(data, directory)
            verify_promotion_price(api, price)
            set_product_price(api, baseline["product_id"], price)
        with allure.step("3 - Yangi narx va room bog‘lanishi, oldingi narxlar o‘zgarmagan"):
            actual = prices_after_update(api, baseline["product_id"], price, before)
            if set(actual) != set(before) | {(identity, "-1")}:
                raise APIError("Mahsulot narxlari ro‘yxatida kutilmagan o‘zgarish bor")
            if room_price_ids(api, baseline["room_id"]) != before_ids | {identity}:
                raise APIError("Room narx bog‘lanishlari oldingi ro‘yxat + yangi narxga teng emas")
            data["status"] = "price_ready"
            resource_status(data, "price", "passed")
    except Exception as error:
        data.update(status="failed", error_type=type(error).__name__)
        resource_status(data, "price", "failed")
        raise
    finally:
        _persist(data, directory)
        allure.attach(json.dumps(data, ensure_ascii=False), "Mixed aksiyalar tayyorlovi", allure.attachment_type.JSON)
        state.close()


def _prepare_action(baseline, data, directory, *, kind):
    if not resource_ready(data, "price"):
        raise APIError("Mixed aksiya uchun narx/to‘lov tayyorlovi tugashi kerak")
    resource_status(data, kind, "process")
    state = ModuleSetupState(directory / "state.json", deepcopy(baseline))
    contract = "quantity_bonus" if kind == "bonus" else "quantity_discount"
    forced, reward = ("Y", "1") if kind == "bonus" else ("N", "10")
    product_id = str(baseline["product_id_usa"] if kind == "bonus" else baseline["product_id"])
    try:
        api = state.user()
        with allure.step(f"1 - {kind}: A10 sharti, majburiy={forced}; alohida narx va bank to‘lovi"):
            payload = state.payload(contract)
            payload.update(name=f"Order mixed {kind}-pw{state.code}-{data['run_id']}",
                           code=f"mixed-{kind}-{data['run_id']}", forced=forced,
                           price_type_id=[data["prices"]["mixed"]["id"]],
                           payment_type_id=[data["payments"]["bank"]["id"]])
            prepare_reward(payload, product_id, threshold="10", reward=reward)
            data[kind] = {"name": payload["name"], "code": payload["code"], "forced": forced,
                          "threshold": "10", "bonus_value": reward, "product_id": product_id,
                          "start_date": payload["start_date"], "end_date": payload["end_date"]}
            _persist(data, directory)
            data[kind]["action_id"] = save_action(api, contract, payload)
            _persist(data, directory)
        with allure.step("2 - Saved shart, bonus/chegirma va aynan shu narx/payment/roomni tekshirish"):
            verify_action(api, data[kind]["action_id"], payload, forced=forced, label="Mixed aksiya")
            resource_status(data, kind, "passed")
            data["status"] = "passed" if all(resource_ready(data, key) for key in ("bonus", "discount")) else "actions_partial"
    except Exception as error:
        data.update(status="failed", error_type=type(error).__name__)
        resource_status(data, kind, "failed")
        raise
    finally:
        _persist(data, directory)
        allure.attach(json.dumps(data, ensure_ascii=False), "Mixed aksiyalar tayyorlovi", allure.attachment_type.JSON)
        state.close()


def run_prepare_mandatory_bonus(baseline, data, directory):
    """1. Yangi narx tayyor. 2. A10 → B1 majburiy aksiyani yaratish va qayta o‘qish."""
    _prepare_action(baseline, data, directory, kind="bonus")


def run_prepare_optional_discount(baseline, data, directory):
    """1. Guruh narxi tayyor. 2. A10 → 10% ixtiyoriy aksiyani yaratish va qayta o‘qish."""
    _prepare_action(baseline, data, directory, kind="discount")
