"""Umumiy bonus limiti uchun alohida narx, klientlar va aksiya tayyorlovi.

API faqat tayyorlovga tegishli. Buyurtma va limit sarfi UI orqali tekshiriladi.
"""
from copy import deepcopy
from decimal import Decimal
import json
from tests.regression.helpers.retry.state import stable_uuid as uuid4
import allure
import pytest
from tests.api.core.client import APIError, require_fields
from tests.api.helpers.prices import create_price_type, prices_by_card, room_price_ids, save_price, verify_price_type
from tests.api.helpers.promotion import promotion_id, save_promotion, verify_promotion, verify_promotion_scope
from tests.regression.test_orders.helpers.preparations.resources import resource_ready, resource_status
from tests.regression.test_orders.helpers.auth_recovery import RegressionSetupState
from tests.regression.test_orders.helpers.preparations.clients import prepare_order_client

pytestmark = [pytest.mark.regression, pytest.mark.order_positive]


def persist(data, directory):
    path = directory / "bonus-limit-setup.json"
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    temporary.replace(path)


def run_prepare_price(baseline, data, directory):
    """1. Oldingi narx/bog‘lanishlar. 2. Own UZS narx. 3. 7000 va preservation."""
    data.update(status="process", run_id=uuid4("bonus_limit_setup").hex[:12], limit="2", retention="retained")
    for name in ("clients", "prices", "orders"):
        data.setdefault(name, {})
    resource_status(data, "price", "process")
    state = RegressionSetupState(directory / "state.json", deepcopy(baseline))
    try:
        api = state.user()
        with allure.step("1 - Mavjud narxlar va xona bog‘lanishlarini o‘qish"):
            before = prices_by_card(api, baseline["product_id"])
            before_ids = room_price_ids(api, baseline["room_id"])
        with allure.step("2 - Bonus limiti guruhi uchun alohida UZS narx turi"):
            name = f"Order bonus limit UZS-pw{state.code}-{data['run_id']}"
            identity = create_price_type(api, state, name=name, code=f"quota-{data['run_id']}")
            data["prices"]["quota"] = {"id": identity, "name": name, "unit_price": "7000"}
            persist(data, directory)
            verify_price_type(api, identity, name=name)
        with allure.step("3 - Yangi narx 7000; oldingi narxlar va bog‘lanishlar o‘zgarmagan"):
            save_price(api, baseline["product_id"], identity, 7000)
            if prices_by_card(api, baseline["product_id"]) != {**before, (identity, "-1"): Decimal("7000")}:
                raise APIError("Yangi narx yoki oldingi narxlar saqlanishi mos emas")
            if room_price_ids(api, baseline["room_id"]) != before_ids | {identity}:
                raise APIError("Xona narx bog‘lanishlari mos emas")
            data["status"] = "price_ready"
            resource_status(data, "price", "passed")
    except Exception:
        data["status"] = "failed"
        resource_status(data, "price", "failed")
        raise
    finally:
        persist(data, directory)
        allure.attach(json.dumps(data, ensure_ascii=False), "Umumiy bonus limiti tayyorlovi", allure.attachment_type.JSON)
        state.close()


def run_prepare_client(baseline, data, directory, kind):
    """1. Own aktiv klient. 2. Saved identity. 3. Additive xona attachment."""
    data.setdefault("clients", {})
    data["clients"][kind] = prepare_order_client(baseline, purpose="bonus-limit", kind=kind, directory=directory)
    persist(data, directory)


def run_prepare_action(baseline, data, directory):
    """1. 10 dona uchun bonus1, global cap2. 2. Saved qoida va isolation."""
    if not resource_ready(data, "price"):
        raise APIError("Bonus limiti uchun tekshirilgan narx tayyorlovi kerak")
    resource_status(data, "bonus", "process")
    state = RegressionSetupState(directory / "state.json", deepcopy(baseline))
    try:
        api = state.user()
        with allure.step("1 - 10 dona uchun bonus1, barcha klientlar uchun umumiy limit2"):
            payload = state.payload("cyclic_bonus")
            payload.update(name=f"Order global bonus limit-pw{state.code}-{data['run_id']}", code=f"quota-action-{data['run_id']}", forced="N", price_type_id=[data["prices"]["quota"]["id"]])
            reward = payload["conditions"][0]["bonuses"][0]["products"][0]
            reward.update(product_id=str(baseline["product_id_usa"]), value="1", max_value="")
            payload["bonus_limits"] = [{"product_id": str(baseline["product_id_usa"]), "inventory_kind": "G", "limit_quant": "2"}]
            save_promotion(api, "cyclic_bonus", payload)
            identity = promotion_id(api, payload["name"])
            data["bonus"] = {"action_id": identity, "name": payload["name"]}
            persist(data, directory)
        with allure.step("2 - Saved cyclic qoida, boshqa bonus mahsuloti va global limit"):
            model = verify_promotion(api, identity, payload)
            require_fields(model, forced="N", condition_operator=payload["condition_operator"])
            saved_reward = model["conditions"][0]["bonuses"][0]["products"][0]
            if "max_value" not in saved_reward or saved_reward["max_value"] not in (None, ""):
                raise APIError("Bonus max_value bo‘sh bo‘lishi kerak: global limit boshqa chegara bilan almashtirilmaydi")
            verify_promotion_scope(model, payload, label="Global bonus", include_payments=False)
            # Captured action.html maps product_id,name,inventory_kind,kind_name,limit_quant,used_quant.
            limits = model["bonus_limits"]
            if len(limits) != 1 or str(limits[0][0]) != str(baseline["product_id_usa"]) or limits[0][2] != "G" or Decimal(str(limits[0][4])) != 2:
                raise APIError("Saved umumiy bonus limiti mahsulot/tur/miqdori mos emas")
            data["status"] = "passed"
            resource_status(data, "bonus", "passed")
    except Exception:
        data["status"] = "failed"
        resource_status(data, "bonus", "failed")
        raise
    finally:
        persist(data, directory)
        allure.attach(json.dumps(data, ensure_ascii=False), "Umumiy bonus limiti tayyorlovi", allure.attachment_type.JSON)
        state.close()
