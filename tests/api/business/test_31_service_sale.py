"""API-31 · 7 000 so‘mlik tovar va 3 000 so‘mlik xizmat sotish"""
from decimal import Decimal

import allure
import pytest

from tests.api.core.client import positive_id, require_fields
from tests.api.core.endpoints import orders, products
from tests.api.core.public_client import (
    accepted, check, evidence, exported_order, import_one, one, read_after_import, records,
)
from tests.api.core.reporting import business_case
from tests.api.helpers.catalog import attach_qa_service, product_data, qa_measure
from tests.api.helpers.inventory import stock
from tests.api.helpers.order_lists import product_tuple
from tests.api.helpers.reservations import stocked_sale
from tests.api.helpers.sale import order_data


pytestmark = pytest.mark.api_external


def service_card(api, item, identity):
    reply = read_after_import(
        lambda: products.service_export(api, {"code": item["code"]}),
        lambda data: any(r.get("name") == item["name"] for r in records(data, "service")),
    )
    return one(reply, "service", service_id=identity, code=item["code"], name=item["name"],
               state="A", measure_code=item["measure_code"])


def run_service_sale(smartup):
    """1–3. Kirim. 4. Xizmat. 5–6. Sotuv va summa. 7. Qoldiq."""
    state, api, setup = smartup
    prepared, sale = stocked_sale(smartup)
    ref, _, goods, warehouse = prepared
    with allure.step("4 · Xizmatni yaratish va nomini shu kod bilan yangilash"):
        code = "SVC" + ref
        item = product_data(code, qa_measure(state, setup, "S"))
        accepted(products.service_import(api, {"service": [item]}), code=code)
        identity = attach_qa_service(state, setup, code)
        service_card(api, item, identity)
        item.update(name=code + "-new", state="P")
        accepted(products.service_import(api, {"service": [item]}), code=code)
        service_card(api, item, identity)
        check("Noma’lum xizmat", records(products.service_export(api, {"code": "X" + ref}), "service"), [])
        evidence("Xizmat", service=identity, code=code, name=item["name"])
    with allure.step("5 · Bir dona tovar va bitta xizmatni birga sotish"):
        data = order_data(prepared, sale, units=1, status="A")
        data["order_products"].append({"product_code": code, "external_id": ref + "S",
                                       "order_quant": "1", "product_price": "3000",
                                       "price_type_code": sale["price"]})
        order = positive_id(import_one(api, orders.order_import, "order", data)["deal_id"])
        evidence("Xizmatli buyurtma", order=order, product=goods["id"], service=identity)
    with allure.step("6 · Ikkala qator va 10 000 so‘mni eksportda tekshirish"):
        row = exported_order(api, orders.order_export, order, "A")
        require_fields(row, person_code=sale["client"], currency_code="860")
        check("Jami", Decimal(row["total_amount"]), 10000)
        expected = [(goods["id"], 1, 7000), (identity, 1, 3000)]
        check("Tovar va xizmat", sorted(map(product_tuple, row["order_products"])), sorted(expected))
    with allure.step("7 · Ombordan 10 donaning faqat bittasi chiqdi"):
        check("Tovar qoldig‘i", stock(api, warehouse, goods), (9, 9))
        require_fields(service_card(api, item, identity), name=item["name"])


case = business_case(
    run_service_sale, "API-31 · 7 000 so‘mlik tovar va 3 000 so‘mlik xizmat sotish",
)


@case
def test_31_service_sale(smartup):
    run_service_sale(smartup)
