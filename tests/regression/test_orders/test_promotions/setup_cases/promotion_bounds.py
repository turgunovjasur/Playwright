"""ORD-12..14 uchun guruhga tegishli ixtiyoriy aksiyalar."""
from copy import deepcopy
from datetime import datetime
from decimal import Decimal

import allure

from tests.api.core.client import positive_id, require_fields
from tests.api.helpers.currency import DATE_FORMAT, currency_rates
from tests.api.helpers.promotion import (
    PROMOTION_TABLE, promotion_by_name, save_promotion, verify_promotion, verify_promotion_scope,
)
from tests.regression.helpers.retry.reconcile import exact_row
from tests.regression.helpers.retry.state import stable_uuid
from tests.regression.test_orders.helpers.auth_recovery import RegressionSetupState


def run_prepare_bounds(baseline, workflow, directory):
    """1. Bitta USD narx turi va guruh tovariga uchta alohida aksiya yaratish.
    2. Saqlangan chegaralar, bonus, amal qilish muddati va doirasini tekshirish.
    """
    state = RegressionSetupState(directory / "promotion-bounds.json", deepcopy(baseline))
    actions = {"unit_price": "100"}
    try:
        api = state.user()
        for key, contract, lower, upper in (
            ("bonus", "quantity_bonus", "3", "5"),
            ("discount", "amount_discount", "300", "500"),
            ("cyclic", "cyclic_bonus", "3", ""),
        ):
            suffix = stable_uuid(contract).hex[:12]
            payload = state.payload(contract)
            if key == "discount":
                # Smartup compares amount conditions in the branch's base currency.
                with allure.step("300–500 USD chegaralarini amaldagi kurs bilan so‘mga aylantirish"):
                    day = datetime.strptime(payload["start_date"], DATE_FORMAT).date()
                    rates = currency_rates(api, baseline["currency_id"])
                    effective = max((date for date in rates if date <= day), default=None)
                    if effective is None or rates[effective] <= 0:
                        raise AssertionError(f"{day} uchun musbat USD kursi topilmadi")
                    rate = rates[effective]
                    lower, upper = (format((Decimal(value) * rate).normalize(), "f") for value in (lower, upper))
            payload.update(name=f"Order {key}-{suffix}", code=f"rg-{key}-{suffix}",
                           forced="N", price_type_id=[str(baseline["price_type_id_usa"])])
            condition = payload["conditions"][0]
            condition["rules"][0].update(main_value=lower, extra_value=upper)
            reward = condition["bonuses"][0]["products"][0]
            if key == "discount":
                reward.update(product_id=baseline["product_id"], value="10")
            else:
                reward.update(product_id=baseline["product_id_usa"], value="1")
            with allure.step(f"1 - {payload['name']} aksiyasini saqlash"):
                if exact_row(api, PROMOTION_TABLE, "action_id", "name", payload["name"]) is None:
                    save_promotion(api, contract, payload)
            with allure.step(f"2 - {payload['name']} shartlari va amal qilish doirasini qayta o‘qish"):
                row = promotion_by_name(api, payload["name"], "start_date", "end_date", "action_state")
                require_fields(row, name=payload["name"], start_date=payload["start_date"],
                               end_date=payload["end_date"], action_state="A")
                identity = positive_id(row["action_id"])
                model = verify_promotion(api, identity, payload)
                require_fields(model, forced="N")
                if upper:
                    require_fields(model["conditions"][0]["rules"][0], extra_value=upper)
                verify_promotion_scope(model, payload, label=payload["name"], error=AssertionError)
                actions[key] = {"name": payload["name"], "action_id": identity}
        workflow["promotions"] = actions
    finally:
        state.close()
