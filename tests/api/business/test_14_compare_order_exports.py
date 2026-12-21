"""API-14 · Ikki buyurtma va uch qatorni V2, V3 va klassik eksportda solishtirish"""
from decimal import Decimal

import allure
import pytest

from tests.api.core import pending
from tests.api.core.client import APIError, positive_id, require_fields
from tests.api.core.endpoints import lists, orders as orders_api
from tests.api.core.public_client import check, evidence, exported_order, import_one, one
from tests.api.core.reporting import business_case
from tests.api.helpers.order_lists import product_tuple
from tests.api.helpers.receipts import prepare, receive_purchase
from tests.api.helpers.reservations import stocked_sale
from tests.api.helpers.sale import order_data


pytestmark = pytest.mark.api_external


def read_pages(external, method, ids, expected):
    endpoint = method.__name__
    rows, seen = [], set()
    headers = {"limit": "1"}
    for _ in range(expected + 1):
        reply = method(external, {"deal_ids": ids}, headers=headers)
        page, meta = reply["data"], reply["meta"]
        check("Sahifa miqdori", int(meta["count"]), len(page))
        cursor = str(meta["next_cursor"])
        if not page:
            check("Oxirgi sahifa", cursor, "-1")
            check("Barcha qatorlar", len(rows), expected)
            return rows
        check("Bir sahifada bir qator", len(page), 1)
        if not cursor or cursor in seen or cursor == "-1":
            raise APIError(f"{endpoint} · noto‘g‘ri cursor {cursor}")
        seen.add(cursor)
        headers["cursor"] = cursor
        rows.extend(page)
    raise APIError(f"{endpoint} · kutilgan {expected} qatordan so‘ng sahifalash tugamadi")


def check_pages(external, orders, sale):
    ids = list(orders)
    headers = read_pages(external, lists.order_list, ids, len(ids))
    check("Buyurtmalar", sorted(str(r["deal_id"]) for r in headers), sorted(ids))
    for row in headers:
        require_fields(row, person_id=sale["person_id"], status="A")
    expected = [(identity, *item) for identity, lines in orders.items() for item in lines]
    lines = read_pages(external, lists.order_products_list, ids, len(expected))
    check("Takrorlanmagan qator ID lari", len({positive_id(r["product_unit_id"]) for r in lines}), len(expected))
    actual = [(str(r["deal_id"]), *product_tuple(r)) for r in lines]
    check("Buyurtma, mahsulot, son, narx", sorted(actual), sorted(expected))
    evidence("V2 · ikkala ro‘yxat yakunlandi", orders=ids, lines=len(actual))


def check_export(external, method, orders, sale):
    for identity, lines in orders.items():
        row = exported_order(external, method, identity, "A")
        require_fields(row, person_code=sale["client"], currency_code="860")
        check("Eksport qatorlari", sorted(map(product_tuple, row["order_products"])), sorted(lines))
        check("Eksport summasi", Decimal(row["total_amount"]), sum(q * p for _, q, p in lines))


def run_order_lists(smartup):
    """1–4. Ikki tovar kirimi. 5. Ikki sotuv. 6. Klassik eksport. 7. V2. 8. V3. 9. Tashqi ID ustuvorligi."""
    state, external, setup = smartup
    prepared, sale = stocked_sale(smartup)
    ref, _, goods, warehouse = prepared
    with allure.step("4 · Ikkinchi tovar va 5 000 so‘mlik narx"):
        extra = prepare(smartup, warehouses=[warehouse])
        second_product = extra[2]["id"]
        setup.call("anor/mr/product/product_set_price$save",
                 {"product_id": second_product, "prices": [{"price_type_id": state["price_type_id_uzb"],
                                                           "card_id": "-1", "price": "5000"}]})
        receive_purchase(smartup, extra, (10,))
    with allure.step("5 · Shu mijozga 19 000 va 7 000 so‘mlik ikki buyurtma"):
        data = order_data(prepared, sale, units=2, status="A")
        extra_line = order_data(extra, sale, units=1)["order_products"][0]
        data["order_products"].append(dict(extra_line, product_price="5000"))
        first = positive_id(import_one(external, orders_api.order_import, "order", data)["deal_id"])
        data = order_data(prepared, sale, number=ref + "B", units=1, status="A")
        second = positive_id(import_one(external, orders_api.order_import, "order", data)["deal_id"])
        orders = {first: [(goods["id"], 2, 7000), (second_product, 1, 5000)], second: [(goods["id"], 1, 7000)]}
        check("Ikki buyurtma", len(orders), 2)
        evidence("Eksport uchun buyurtmalar", first=first, second=second)
    with allure.step("6 · Klassik eksportdagi ikkita hujjat va qatorlarni solishtirish"):
        check_export(external, orders_api.order_export, orders, sale)
    with allure.step("7 · Ikkala ID va birinchi ID uchun V2 sahifalarini alohida o‘qish"):
        check_pages(external, orders, sale)
        check_pages(external, {first: orders[first]}, sale)
    with allure.step("8 · V3 eksportida xuddi shu mijoz, status, summa va qatorlar"):
        check_export(external, orders_api.order_v3_export, orders, sale)
    with allure.step("9 · V3 da ikkinchi buyurtma tashqi kodi birinchi buyurtma ID sidan ustun"):
        reply = orders_api.order_v3_export(external, {"deal_id": first, "external_id": ref + "B"})
        selected = one(reply, "order", deal_id=second, person_code=sale["client"])
        check("Ikkinchi buyurtmaning jami", Decimal(selected["total_amount"]), 7000)
        check("Ikkinchi buyurtmaning qatori", list(map(product_tuple, selected["order_products"])), orders[second])


case = business_case(
    run_order_lists, "API-14 · Ikki buyurtma va uch qatorni V2, V3 va klassik eksportda solishtirish",
    pending.order_v3_export,
)


@case
def test_14_compare_order_exports(smartup):
    run_order_lists(smartup)
