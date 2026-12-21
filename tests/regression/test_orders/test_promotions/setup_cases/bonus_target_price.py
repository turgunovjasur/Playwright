"""Ikkinchi UZS narx turi aksiya qo‘llanmaydigan sotuv uchun."""
from copy import deepcopy
from decimal import Decimal

from tests.api.core.client import positive_id
from tests.api.helpers.prices import create_price_type, price_rows, room_price_ids, save_price, verify_price_type
from tests.regression.helpers.retry.reconcile import exact_row
from tests.regression.helpers.retry.state import RetryBlocked, stable_uuid
from tests.regression.test_orders.helpers.auth_recovery import RegressionSetupState


def run_prepare_target_price(baseline, workflow, directory):
    """1. Guruh uchun narx turini topish yoki yaratish. 2. Ikkala narxni tekshirish."""
    suffix = stable_uuid("bonus_target_price").hex[:12]
    code, name = f"bp-{suffix}", f"Order bonus UZS-{suffix}"
    state = RegressionSetupState(directory / "target-price-state.json", deepcopy(baseline))
    try:
        api = state.user()
        row = exact_row(api, "anor/mkr/price_type_list:table", "price_type_id", "code", code)
        if row is None:
            target = create_price_type(api, state, name=name, code=code)
        else:
            target = positive_id(row["price_type_id"])
        verify_price_type(api, target, name=name, code=code)
        room_types = room_price_ids(api, baseline["room_id"])
        original = str(baseline["price_type_id_uzb"])
        if target == original or target not in room_types:
            raise RetryBlocked("Xonada ikkinchi mustaqil UZS narx turi kerak")

        def prices():
            rows = price_rows(api, baseline["product_id"])
            return {str(r[0]): Decimal(str(r[5])) for r in rows if str(r[3]) == "-1" and r[5] not in ("", None)}

        before = prices()
        if before.get(original) != 1000 or before.get(target) not in (None, 1500):
            raise RetryBlocked("Guruh mahsulotining boshlang‘ich narxlari mos emas")
        if target not in before:
            save_price(api, baseline["product_id"], target, 1500)
        if prices() != {**before, target: Decimal(1500)}:
            raise AssertionError("Mahsulotning eski va yangi narxlari saqlanmadi")
        workflow["target_price"] = name
    finally:
        state.close()
