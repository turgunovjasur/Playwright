"""Katalog narxini almashtirish va saqlangan qiymatni qayta o‘qish."""
from decimal import Decimal

import allure

from tests.api.core.client import require_fields
from tests.regression.helpers.preparation.catalog_price_history import (
    PRICE_SAVE, price_change_attempted, price_payload,
)
from tests.regression.helpers.retry.state import ACTIVE, RetryBlocked
from tests.regression.test_orders.helpers.auth_recovery import RegressionSetupState


def run_change_catalog_price(baseline, catalog, workflow, directory):
    """1. Own SKUni tasdiqlash. 2. 1 000 → 1 500. 3. Katalogdan qayta o‘qish."""
    product = catalog["goods"]
    price_type_id = str(baseline["price_type_id_uzb"])
    state = RegressionSetupState(directory / "catalog-price-state.json", dict(baseline))
    try:
        api = state.user()
        require_fields(api.model("anor/mr/product/inventory_view", product_id=product["id"]),
                       name=product["name"], code=product["code"], state="A")

        def read_price():
            prices = api.model("anor/mr/product/product_set_price", product_id=product["id"])["prices"]
            rows = [row for row in prices if str(row[0]) == price_type_id and str(row[3]) == "-1"]
            if len(rows) != 1 or rows[0][5] in ("", None):
                raise AssertionError("Own SKUning kartasiz katalog narxi yagona emas yoki bo‘sh")
            return Decimal(str(rows[0][5]))

        with allure.step("Birinchi order saqlangach faqat guruh SKU narxini 1 500 qilish"):
            prior = read_price()
            changed = price_payload(product["id"], price_type_id, 1500)
            if prior == 1000:
                api.call(PRICE_SAVE, changed)
            else:
                journal = ACTIVE.get()
                previous = journal.source if journal else {}
                if prior != 1500 or not price_change_attempted(previous, changed):
                    raise RetryBlocked("Katalog narxi kutilmaganda o‘zgargan; ustidan yozilmadi")
            if read_price() != 1500:
                raise AssertionError("Own SKU katalogida 1 500 so‘m saqlanmadi")
            workflow["verified_catalog_price"] = changed
    finally:
        state.close()
