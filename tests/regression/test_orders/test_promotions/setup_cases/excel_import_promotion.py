"""Excel importiga bog‘liq A5→B1 aksiya tayyorlovi."""

from copy import deepcopy

import allure

from tests.api.core.client import positive_id, require_fields
from tests.api.helpers.promotion import (
    PROMOTION_TABLE, promotion_by_name, save_promotion, verify_promotion, verify_promotion_scope,
)
from tests.regression.helpers.retry.reconcile import exact_row
from tests.regression.helpers.retry.state import stable_uuid
from tests.regression.test_orders.helpers.auth_recovery import RegressionSetupState


def run_prepare_import_promotion(baseline, workflow, directory, *, label="Excel"):
    """1. Guruh SKUlari uchun besh donaga bitta ixtiyoriy bonus yaratish.
    2. Saqlangan aksiya, muddat, ombor, narx va xona shartlarini tekshirish.
    """
    state = RegressionSetupState(directory / "import-promotion-state.json", deepcopy(baseline))
    try:
        api = state.user()
        suffix = stable_uuid("excel_bonus").hex[:12]
        payload = state.payload("quantity_bonus")
        payload.update(name=f"Order {label} 5+1-{suffix}", code=f"{label.lower()}-bonus-{suffix}", forced="N")
        condition = payload["conditions"][0]
        condition["rules"][0]["main_value"] = "5"
        condition["bonuses"][0]["products"][0].update(product_id=baseline["product_id_usa"], value="1")
        with allure.step("1 - Shu guruhning tovari uchun A5 → B1 ixtiyoriy aksiyasini tayyorlash"):
            existing = exact_row(api, PROMOTION_TABLE, "action_id", "name", payload["name"])
            if existing is None:
                save_promotion(api, "quantity_bonus", payload)
        with allure.step("2 - Saqlangan aksiyaning sharti, bonusi va qo‘llanish doirasini tekshirish"):
            row = promotion_by_name(api, payload["name"], "start_date", "end_date", "action_state")
            require_fields(row, name=payload["name"], start_date=payload["start_date"],
                           end_date=payload["end_date"], action_state="A")
            action_id = positive_id(row["action_id"])
            model = verify_promotion(api, action_id, payload)
            require_fields(model, forced="N")
            verify_promotion_scope(model, payload, label="Saqlangan aksiya", error=AssertionError)
            workflow["promotions"] = {"unit_price": "1000", "bonus": {"name": payload["name"], "action_id": action_id}}
    finally:
        state.close()
